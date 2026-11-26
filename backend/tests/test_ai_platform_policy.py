import unittest
from unittest.mock import patch
from datetime import date, datetime, timezone
from types import SimpleNamespace
from uuid import uuid4

from sqlalchemy.dialects import postgresql

from app.ai.llm_service import CommunityExtraction, RiskExplanation, analyze_community_text, contains_identifiers
from app.ai.shortage_model import POLICY_VERSION, assess_evidence
from app.services.risk_engine import _candidate_pairs, _collect, _save_assessment


class _CompileOnlySession:
    def __init__(self):
        self.statements = []

    async def execute(self, statement):
        statement.compile(dialect=postgresql.dialect())
        self.statements.append(statement)
        return _CompileOnlyResult()


class _CompileOnlyResult:
    def all(self):
        return []

    def one(self):
        return SimpleNamespace(current=0, previous=0)

    def scalar_one(self):
        return 0


class RiskPolicyTests(unittest.TestCase):
    def test_missing_sources_are_not_treated_as_zero_risk(self):
        result = assess_evidence(
            stock={"reports": 0, "out_of_stock": 0},
            community={"independent_reports": 0, "availability_confirmations": 0},
            demand={"current": 0, "previous": 0},
            min_stock_reports=3, min_community_reports=3, min_demand_records=5,
        )
        self.assertEqual(result["status"], "insufficient_data")
        self.assertIsNone(result["risk_score"])

    def test_sufficient_source_groups_produce_deterministic_score(self):
        kwargs = dict(
            stock={"reports": 4, "low_stock": 3},
            community={"independent_reports": 4, "availability_confirmations": 1},
            demand={"current": 8, "previous": 4},
            min_stock_reports=3, min_community_reports=3, min_demand_records=5,
        )
        first = assess_evidence(**kwargs)
        second = assess_evidence(**kwargs)
        self.assertEqual(first, second)
        self.assertEqual(first["status"], "assessed")
        self.assertEqual(first["risk_score"], 82)
        self.assertEqual(POLICY_VERSION, "evidence-average-v1")


class PrivacyGuardTests(unittest.TestCase):
    def test_identifier_patterns_are_blocked(self):
        self.assertTrue(contains_identifiers("contact patient@example.com"))
        self.assertTrue(contains_identifiers("appelez 22123456"))
        self.assertTrue(contains_identifiers("numéro 12345678"))

    def test_plain_shortage_observation_can_be_deidentified(self):
        self.assertFalse(contains_identifiers("Je ne trouve pas ce médicament à Sousse"))

    def test_extraction_contract_rejects_unknown_labels_and_extra_fields(self):
        valid = {"language": "fr", "intent": "NEED", "availability_claim": "unavailable", "requires_review": False,
                 "medicine_mention": "", "region_mention": "Sousse", "reason": "The author cannot find it."}
        self.assertEqual(CommunityExtraction.model_validate(valid).intent, "NEED")
        with self.assertRaises(ValueError):
            CommunityExtraction.model_validate({**valid, "intent": "SHORTAGE_CONFIRMED"})
        with self.assertRaises(ValueError):
            CommunityExtraction.model_validate({**valid, "patient_id": "private"})

    def test_risk_explanation_requires_all_role_specific_fields(self):
        valid = {"doctor": "Éléments à vérifier avec les données agrégées.",
                 "pharmacist": "Vérifiez les déclarations de stock récentes.",
                 "patient": "Contactez votre pharmacien; ce signal n'est pas confirmé."}
        self.assertEqual(RiskExplanation.model_validate(valid).patient, valid["patient"])
        with self.assertRaises(ValueError):
            RiskExplanation.model_validate({"patient": valid["patient"]})


class LLMFallbackTests(unittest.IsolatedAsyncioTestCase):
    async def test_external_inference_is_disabled_by_default_configuration(self):
        with patch("app.ai.llm_service.settings.llm_enabled", False):
            self.assertIsNone(await analyze_community_text("Je ne trouve pas ce médicament à Sousse"))


class RiskQueryBuildTests(unittest.IsolatedAsyncioTestCase):
    async def test_aggregation_and_upsert_queries_compile_for_postgres(self):
        session = _CompileOnlySession()
        await _candidate_pairs(session)
        await _collect(session, uuid4(), uuid4(), date.today())
        await _save_assessment(session, uuid4(), uuid4(),
            {"status": "insufficient_data", "risk_score": None, "level": None,
             "explanation": ["Données insuffisantes"]}, {"stock": {}},
            datetime.now(timezone.utc), llm_explanation=None, llm_model=None,
            evidence_hash="0" * 64)
        self.assertEqual(len(session.statements), 9)


if __name__ == "__main__":
    unittest.main()
