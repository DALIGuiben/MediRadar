"""Real PostgreSQL integration tests. Every test runs in an outer rollback transaction."""
import unittest
import asyncio
from uuid import uuid4
import httpx
from sqlalchemy import select, update, text
from sqlalchemy.ext.asyncio import AsyncSession
from app.main import app
from app.config import settings
from app.db.session import engine, get_session
from app.models.doctor import Doctor, ShortageAlert, Patient
from app.models.platform import User, PharmacyStock, SubstitutionDecision, AuthSession, Prescription
from app.routers.auth import attempts
from app.ai.community_analyzer import CommunityPostAnalyzer

class PlatformTest(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        asyncio.get_running_loop().set_debug(False)
        attempts.clear()
        self.connection = await engine.connect()
        self.transaction = await self.connection.begin()
        async def testing_session():
            async with AsyncSession(self.connection, expire_on_commit=False, join_transaction_mode="create_savepoint") as session:
                yield session
        app.dependency_overrides[get_session] = testing_session
        self.client = httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test")
        self.sessions = {}
        if not getattr(app.state, "community_analyzer", None):
            analyzer = CommunityPostAnalyzer()
            analyzer.load()
            app.state.community_analyzer = analyzer
        for role, email in (("doctor","medecin@example.com"), ("pharmacy","pharmacie@example.com"), ("patient","patient@example.com")):
            response = await self.client.post("/api/v1/auth/login", json={"email":email,"password":settings.demo_password})
            self.assertEqual(response.status_code,200,response.text)
            self.sessions[role] = dict(response.cookies.items())
        self.client.cookies.clear()

    async def asyncTearDown(self):
        await self.client.aclose()
        app.dependency_overrides.clear()
        await self.transaction.rollback()
        await self.connection.close()
        await engine.dispose()

    async def request(self, role, path, method="GET", body=None, status=200):
        self.client.cookies.clear()
        for name, value in self.sessions[role].items():
            self.client.cookies.set(name, value)
        response = await self.client.request(method, "/api/v1/"+path,
            headers={"Origin": settings.frontend_url}, json=body)
        self.assertEqual(response.status_code,status,response.text)
        return response.json() if response.content else None

    async def test_login_refresh_logout_and_invalid_credentials(self):
        bad = await self.client.post("/api/v1/auth/login",json={"email":"medecin@example.com","password":"wrong"})
        self.assertEqual(bad.status_code,401)
        valid = await self.client.post("/api/v1/auth/login",json={"email":"medecin@example.com","password":settings.demo_password})
        self.assertNotIn("password",valid.text)
        self.assertNotIn("access_token", valid.json())
        self.assertNotIn("token_type", valid.json())
        self.assertIn("HttpOnly",valid.headers["set-cookie"])
        old_access_cookie = self.client.cookies.get("mediradar_access")
        refresh_cookie = self.client.cookies.get("mediradar_refresh")
        refreshed = await self.client.post("/api/v1/auth/refresh",headers={"Origin":settings.frontend_url})
        self.assertEqual(refreshed.status_code,200,refreshed.text)
        self.assertNotIn("access_token", refreshed.json())
        self.assertNotEqual(refresh_cookie,self.client.cookies.get("mediradar_refresh"))
        logout = await self.client.post("/api/v1/auth/logout",headers={"Origin":settings.frontend_url})
        self.assertEqual(logout.status_code,204)
        denied = await self.client.get("/api/v1/auth/me",cookies={"mediradar_access":old_access_cookie})
        self.assertEqual(denied.status_code,401)

        # The access cookie authenticates, but bearer-only requests are no longer accepted.
        await self.request("doctor", "doctor/context")
        active_access_cookie = self.client.cookies.get("mediradar_access")
        self.client.cookies.clear()
        bearer_only = await self.client.get("/api/v1/auth/me",headers={"Authorization":"Bearer "+active_access_cookie})
        self.assertEqual(bearer_only.status_code,401)

    async def test_role_protection_and_cookie_csrf(self):
        self.assertEqual((await self.client.get("/api/v1/doctor/dashboard")).status_code,401)
        await self.request("patient","doctor/dashboard",status=403)
        await self.request("pharmacy","patient/dashboard",status=403)
        await self.request("doctor","pharmacy/stock",status=403)
        await self.client.post("/api/v1/auth/login",json={"email":"pharmacie@example.com","password":settings.demo_password})
        rows = await self.request("pharmacy","pharmacy/stock")
        missing_origin = await self.client.put("/api/v1/pharmacy/stock/"+rows[0]["medicine"]["uuid"],json={"quantity":3})
        self.assertEqual(missing_origin.status_code, 403)
        denied = await self.client.put("/api/v1/pharmacy/stock/"+rows[0]["medicine"]["uuid"],json={"quantity":3},headers={"Origin":"https://untrusted.invalid"})
        self.assertEqual(denied.status_code,403)

    async def test_doctor_dashboard_alerts_patients_and_prescriptions(self):
        dashboard = await self.request("doctor","doctor/dashboard")
        self.assertEqual(dashboard["monitored"],10)
        self.assertGreaterEqual(len(dashboard["alerts"]),8)
        alert = await self.request("doctor","doctor/alerts/alert-001")
        self.assertEqual(alert["riskScore"],92)
        self.assertEqual(len(alert["history"]),7)
        patient = await self.request("doctor","doctor/patients/PAT-2026-0018")
        self.assertTrue(patient["allergies"])
        prescriptions = await self.request("doctor","doctor/patients/PAT-2026-0018/prescriptions")
        self.assertEqual(len(prescriptions[0]["items"]),3)
        await self.request("doctor","doctor/patients/PAT-2026-0110",status=404)
        await self.request("doctor","doctor/alerts/missing",status=404)

    async def test_patient_specific_data_and_notification_ownership(self):
        data = await self.request("patient","patient/dashboard")
        self.assertEqual(data["firstName"],"Ahmed")
        self.assertEqual(len(data["treatments"]),3)
        self.assertNotIn("allergies",data)
        self.assertNotIn("password_hash",str(data))
        mine = await self.request("patient","notifications")
        other = await self.request("doctor","notifications")
        await self.request("patient","notifications/"+other[0]["id"],"PATCH",{"is_read":True},404)
        await self.request("patient","notifications/"+mine[0]["id"],"PATCH",{"is_read":True})
        self.assertTrue((await self.request("patient","notifications"))[0]["isRead"])

    async def test_pharmacy_stock_update_history_conflict_and_validation(self):
        rows = await self.request("pharmacy","pharmacy/stock?q=Metformine")
        row = next(item for item in rows if item["updatedAt"] is not None)
        medicine = row["medicine"]["uuid"]
        async with AsyncSession(self.connection, join_transaction_mode="create_savepoint") as session:
            other_user = await session.scalar(select(User).where(User.email=="pharmacie2@example.com"))
            other_before = await session.scalar(select(PharmacyStock.quantity).where(PharmacyStock.pharmacy_id==other_user.pharmacy_id,PharmacyStock.medicine_id==medicine))
        updated = await self.request("pharmacy","pharmacy/stock/"+medicine,"PUT",{"quantity":17,"expected_updated_at":row["updatedAt"]})
        self.assertEqual(updated["status"],"available")
        self.assertEqual((await self.request("pharmacy","pharmacy/stock/"+medicine))["quantity"],17)
        history = await self.request("pharmacy","pharmacy/history")
        self.assertEqual(history[0]["quantity"],17)
        await self.request("pharmacy","pharmacy/stock/"+medicine,"PUT",{"quantity":22,"expected_updated_at":row["updatedAt"]},409)
        await self.request("pharmacy","pharmacy/stock/"+medicine,"PUT",{"quantity":-1},422)
        await self.request("pharmacy","pharmacy/stock/"+medicine,"PUT",{"quantity":0,"status":"available"},422)
        async with AsyncSession(self.connection, join_transaction_mode="create_savepoint") as session:
            other_after = await session.scalar(select(PharmacyStock.quantity).where(PharmacyStock.pharmacy_id==other_user.pharmacy_id,PharmacyStock.medicine_id==medicine))
            self.assertEqual(other_before,other_after)

    async def test_pharmacy_can_add_rxnorm_product_without_assuming_it_is_stocked(self):
        matches = await self.request("pharmacy", "medicines?q=Metformin&limit=20")
        product = next(item for item in matches if item["rxnormRxcui"])
        medicine_id = product["uuid"]
        initial = await self.request("pharmacy", f"pharmacy/stock/{medicine_id}")
        self.assertIsNone(initial["quantity"])
        self.assertIsNone(initial["status"])
        added = await self.request("pharmacy", f"pharmacy/stock/{medicine_id}", "PUT", {"quantity": 4})
        self.assertEqual(added["medicine"]["rxnormRxcui"], product["rxnormRxcui"])
        self.assertEqual(added["quantity"], 4)
        self.assertEqual(added["status"], "low")
        persisted = await self.request("pharmacy", f"pharmacy/stock/{medicine_id}")
        self.assertEqual(persisted["quantity"], 4)

    async def test_substitution_persistence_and_safety(self):
        path="doctor/substitutions?medicine_id=metformin&patient_id=PAT-2026-0018"
        options=await self.request("doctor",path)
        self.assertEqual(len(options),2)
        body={"medicine_id":"metformin","patient_id":"PAT-2026-0018","suggestion_id":"alt-1","status":"accepted"}
        await self.request("doctor","doctor/substitutions/decisions","POST",body)
        self.assertEqual((await self.request("doctor",path))[0]["decisionStatus"],"accepted")
        body["suggestion_id"]="alt-2"
        await self.request("doctor","doctor/substitutions/decisions","POST",body,409)
        body["status"]="rejected"
        await self.request("doctor","doctor/substitutions/decisions","POST",body)
        body["patient_id"]="PAT-2026-0110"
        await self.request("doctor","doctor/substitutions/decisions","POST",body,404)

    async def test_alert_lifecycle_and_catalog(self):
        await self.request("doctor","doctor/alerts/alert-001/status","PATCH",{"status":"resolved"})
        self.assertNotIn("alert-001",[a["id"] for a in await self.request("doctor","doctor/alerts")])
        self.assertEqual((await self.request("doctor","doctor/alerts/alert-001"))["status"],"resolved")
        catalog=await self.request("patient","medicines?q=Metformine")
        self.assertGreaterEqual(len(catalog),2)
        self.assertEqual((await self.request("patient","medicines/"+catalog[0]["uuid"]))["id"],catalog[0]["id"])

    async def test_shared_rxnorm_catalog_search_is_bounded_and_cross_role(self):
        role_results = {}
        for role in ("patient", "doctor", "pharmacy"):
            role_results[role] = await self.request(role, "medicines?q=Metformin&limit=20")
        patient_rxcuis = {row["rxnormRxcui"] for row in role_results["patient"] if row["rxnormRxcui"]}
        self.assertTrue(patient_rxcuis)
        for role in ("doctor", "pharmacy"):
            self.assertEqual(patient_rxcuis, {row["rxnormRxcui"] for row in role_results[role] if row["rxnormRxcui"]})
        doctor_results = await self.request("doctor", "doctor/medicines?q=metformin&limit=20")
        self.assertEqual(patient_rxcuis, {row["rxnormRxcui"] for row in doctor_results if row["rxnormRxcui"]})
        self.assertLessEqual(len(doctor_results), 20)
        first = await self.request("doctor", "doctor/medicines?q=metformin&limit=5&offset=0")
        second = await self.request("doctor", "doctor/medicines?q=metformin&limit=5&offset=5")
        self.assertFalse({row["uuid"] for row in first} & {row["uuid"] for row in second})
        empty = await self.request("patient", "medicines?limit=5")
        whitespace = await self.request("patient", "medicines?q=%20%20%20&limit=5")
        self.assertEqual([row["uuid"] for row in empty], [row["uuid"] for row in whitespace])
        await self.request("patient", "medicines?q=" + "x" * 201, status=422)

    async def test_registration_validation_and_no_implicit_patient_link(self):
        payload={"email":f"test-{uuid4()}@example.com","password":"Integration-test-1234!","first_name":"Test","last_name":"Fictif","role":"patient"}
        result=await self.client.post("/api/v1/auth/register",json=payload)
        self.assertEqual(result.status_code,201,result.text)
        self.assertEqual((await self.client.post("/api/v1/auth/register",json=payload)).status_code,409)
        login=await self.client.post("/api/v1/auth/login",json={"email":payload["email"],"password":payload["password"]})
        self.assertNotIn("access_token", login.json())
        self.sessions["new"] = dict(login.cookies.items())
        self.assertEqual((await self.request("new","patient/dashboard"))["treatments"],[])
        payload["role"]="admin"
        self.assertEqual((await self.client.post("/api/v1/auth/register",json=payload)).status_code,422)

    async def test_future_signal_storage_without_models(self):
        from app.ai.contracts import NormalizedSignal, RiskOutput
        from app.services.signal_service import store_signal, store_risk
        from app.core.security import now
        async with AsyncSession(self.connection, expire_on_commit=False, join_transaction_mode="create_savepoint") as session:
            alert=await session.scalar(select(ShortageAlert).where(ShortageAlert.code=="alert-001"))
            await store_signal(session,NormalizedSignal(medicine_id=alert.medicine_id,region_id=alert.region_id,source="test",signal_type="availability",raw_value=27,normalized_score=.74,detected_at=now(),description="Fictional test signal"))
            await store_risk(session,alert.id,RiskOutput(risk_score=91,level="critical",explanation=["Stored test result"]))
            await session.commit()
        self.assertEqual((await self.request("doctor","doctor/alerts/alert-001"))["riskScore"],91)
        from app.ai.shortage_model import assess_evidence
        result = assess_evidence(stock={"reports": 0, "low_stock": 0},
            community={"independent_reports": 0, "availability_confirmations": 0},
            demand={"current": 0, "previous": 0}, min_stock_reports=3,
            min_community_reports=3, min_demand_records=5)
        self.assertEqual(result["status"], "insufficient_data")

    async def test_completed_prescriptions_are_not_current_treatments(self):
        async with AsyncSession(self.connection, expire_on_commit=False, join_transaction_mode="create_savepoint") as session:
            patient = await session.scalar(select(Patient).where(Patient.code == "PAT-2026-0018"))
            await session.execute(update(Prescription).where(Prescription.patient_id == patient.id).values(status="completed"))
            await session.commit()
        self.assertEqual(await self.request("patient", "patient/treatments"), [])
        self.assertEqual(await self.request("patient", "patient/alerts"), [])
        self.assertEqual((await self.request("doctor", "doctor/patients/PAT-2026-0018"))["activeTreatments"], [])

    async def test_community_posts_feed_confirmations_and_authentication(self):
        medicine = (await self.request("patient", "medicines"))[0]
        created = await self.request("patient", "community/posts", "POST", {
            "medicine_id": medicine["uuid"], "region": "Sousse", "post_type": "not_found",
            "text": "Metformine mahich mawjouda fi Sousse, lawwejt fi barcha pharmacies.",
        }, 201)
        feed = await self.request("doctor", "community/posts")
        post = next(row for row in feed if row["id"] == created["id"])
        self.assertEqual(post["text"], "Metformine mahich mawjouda fi Sousse, lawwejt fi barcha pharmacies.")
        self.assertEqual(post["analysis"]["status"], "unsupported_language")
        self.assertIsNone(post["analysis"]["label"])
        self.assertEqual(post["sameProblemCount"], 0)
        await self.request("doctor", f"community/posts/{created['id']}/confirmations", "POST", {"confirmation_type": "same_problem"}, 201)
        await self.request("doctor", f"community/posts/{created['id']}/confirmations", "POST", {"confirmation_type": "same_problem"}, 409)
        await self.request("pharmacy", f"community/posts/{created['id']}/confirmations", "POST", {"confirmation_type": "found_available"}, 201)
        refreshed = await self.request("patient", f"community/posts/{created['id']}")
        self.assertEqual(refreshed["sameProblemCount"], 1)
        self.assertEqual(refreshed["foundAvailableCount"], 1)
        english = await self.request("patient", "community/posts", "POST", {
            "region": "Sousse", "text": "I cannot find morphine at any pharmacy in Sousse.",
        }, 201)
        self.assertIn(english["analysis"]["label"], {"NEED", "Available", "NR"})
        self.assertIn(english["analysis"]["status"], {"completed", "requires_review"})
        self.assertFalse(english["isVerified"])
        reread = await self.request("doctor", f"community/posts/{english['id']}")
        self.assertEqual(reread["analysis"]["modelVersion"], "mediradar-en-v2-word_char_tfidf_svm")
        self.assertFalse(reread["isVerified"])
        anonymous = await self.client.post("/api/v1/community/posts", json={"post_type": "other", "text": "Sans session"})
        self.assertEqual(anonymous.status_code, 401)

    async def test_community_inference_failure_keeps_post_and_persists_failure(self):
        class FailingAnalyzer:
            model_version = "test-failing-analyzer"

            def analyze(self, text):
                raise RuntimeError("simulated inference failure")

        original = app.state.community_analyzer
        app.state.community_analyzer = FailingAnalyzer()
        try:
            post = await self.request("patient", "community/posts", "POST", {
                "region": "Sousse", "text": "I cannot find morphine at the pharmacy.",
            }, 201)
            self.assertEqual(post["analysis"]["status"], "failed")
            self.assertEqual(post["analysis"]["modelVersion"], "test-failing-analyzer")
            reread = await self.request("doctor", f"community/posts/{post['id']}")
            self.assertEqual(reread["text"], "I cannot find morphine at the pharmacy.")
            self.assertEqual(reread["analysis"]["status"], "failed")
        finally:
            app.state.community_analyzer = original
