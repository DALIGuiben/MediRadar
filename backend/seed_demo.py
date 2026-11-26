"""Insert the former frontend demo once; reruns preserve existing records."""
import asyncio
import json
from datetime import date, datetime, timezone
from pathlib import Path
from uuid import NAMESPACE_URL, uuid5

from sqlalchemy import text
from sqlalchemy.dialects.postgresql import insert
from app.db.session import SessionFactory, engine
from app.models.doctor import (
    Activity, AlertRiskHistory, Doctor, DoctorRegion, Medicine, Patient,
    PatientAllergy, PatientCondition, PatientMedication, Region,
    ShortageAlert, ShortageSignal, SubstitutionSuggestion, SubstitutionWarning,
)


def uid(kind, code):
    return uuid5(NAMESPACE_URL, f"mediradar/demo/{kind}/{code}")


async def seed():
    data = json.loads((Path(__file__).parent / "seed/demo.json").read_text(encoding="utf-8"))
    async with SessionFactory.begin() as session:
        await session.execute(text("SELECT pg_advisory_xact_lock(726194082)"))

        async def add(model, key, **values):
            await session.execute(insert(model).values(id=uid(model.__tablename__, key), **values).on_conflict_do_nothing())

        regions = sorted({a["region"] for a in data["alerts"]})
        for region in regions:
            await add(Region, region, name=region)
        profile = data["doctor"]
        doctor_id = uid("doctors", profile["code"])
        await add(Doctor, profile["code"], code=profile["code"], first_name=profile["firstName"], last_name=profile["lastName"],
            specialty=profile["specialty"], reference_region_id=uid("regions", profile["referenceRegion"]))
        for region in regions:
            await add(DoctorRegion, region, doctor_id=doctor_id, region_id=uid("regions", region))
        for m in data["medicines"]:
            await add(Medicine, m["id"], code=m["id"], name=m["name"], active_ingredient=m["activeIngredient"],
                dosage=m["dosage"], form=m["form"], therapeutic_class=m["therapeuticClass"])
        for p in data["patients"]:
            patient_id = uid("patients", p["id"])
            # Original demo provided only ages; these are fictional January 1 birth dates.
            await add(Patient, p["id"], code=p["id"], doctor_id=doctor_id, first_name=p["firstName"], last_name=p["lastName"], date_of_birth=date(2026-p["age"], 1, 1))
            for t in p["activeTreatments"]:
                await add(PatientMedication, f'{p["id"]}/{t["medicineId"]}', patient_id=patient_id, medicine_id=uid("medicines", t["medicineId"]))
            for model, key in [(PatientAllergy, "allergies"), (PatientCondition, "conditions")]:
                for name in p[key]:
                    await add(model, f'{p["id"]}/{name}', patient_id=patient_id, name=name)
            for i, e in enumerate(p["history"]):
                code = f'{p["id"]}/history/{i}'
                await add(Activity, code, code=code, doctor_id=doctor_id, patient_id=patient_id,
                    description=e["description"], occurred_at=datetime.fromisoformat(e["date"]), href=f'/medecin/patients/{p["id"]}')
        for a in data["alerts"]:
            alert_id = uid("shortage_alerts", a["id"])
            detected = datetime.fromisoformat(a["detectedAt"])
            await add(ShortageAlert, a["id"], code=a["id"], medicine_id=uid("medicines", a["medicineId"]), region_id=uid("regions", a["region"]),
                risk_score=a["riskScore"], level=a["level"], stock_status=a["stockStatus"], affected_pharmacies=a["affectedPharmacies"],
                low_stock_pharmacies=a["lowStockPharmacies"], available_pharmacies=a["availablePharmacies"],
                prescription_increase=a["prescriptionIncrease"], detected_at=detected, updated_at=detected)
            for i, h in enumerate(a["history"]):
                await add(AlertRiskHistory, f'{a["id"]}/{i}', alert_id=alert_id, risk_score=h["score"], recorded_at=datetime(2026,10,i+6,tzinfo=timezone.utc))
            signals = [
                ("Prescriptions", f'+{a["prescriptionIncrease"]} % de prescriptions cette semaine — tendance agrégée simulée sur 7 jours.'),
                ("Pharmacies", f'{a["affectedPharmacies"]} pharmacies signalent une rupture — disponibilité régionale déclarée, fictive.'),
                ("Signaux publics", "Augmentation des signalements de non-disponibilité — signaux agrégés croisés avec les autres sources."),
            ]
            for i, (title, description) in enumerate(signals):
                await add(ShortageSignal, f'{a["id"]}/{i}', alert_id=alert_id, title=title, description=description, position=i)
        for e in data["activities"]:
            await add(Activity, e["id"], code=e["id"], doctor_id=doctor_id, patient_id=None,
                description=e["description"], occurred_at=datetime.fromisoformat(e["date"]), href=e["href"])
        for a in data["alternatives"]:
            alternative = next((m for m in data["medicines"] if m["name"] == a["name"]), None)
            await add(SubstitutionSuggestion, a["id"], code=a["id"], original_medicine_id=uid("medicines", "metformin"),
                alternative_medicine_id=uid("medicines", alternative["id"]) if alternative else None, patient_id=None,
                placeholder_name=None if alternative else a["name"], placeholder_ingredient=None if alternative else a["activeIngredient"],
                placeholder_class=None if alternative else a["therapeuticClass"], reason=a["reason"], availability=a["availability"], status=a["status"], blocked=a["blocked"])
            for i, w in enumerate(a["warnings"]):
                await add(SubstitutionWarning, f'{a["id"]}/{i}', suggestion_id=uid("substitution_suggestions", a["id"]),
                    severity=w["severity"], message=w["message"], position=i)
    await engine.dispose()
    print("Demo seed complete (existing records preserved).")


if __name__ == "__main__":
    asyncio.run(seed())
