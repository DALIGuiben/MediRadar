"""Add fictional PFA users and workflows, without replacing existing records."""
import asyncio
from datetime import date
from sqlalchemy import select, text, update, func
from sqlalchemy.dialects.postgresql import insert
from app.config import settings
from app.core.security import passwords, now
from app.db.session import SessionFactory, engine
from app.models.doctor import Doctor, DoctorRegion, Patient, PatientMedication, PatientCondition, Medicine, Region
from app.models.platform import User, Pharmacy, PharmacyStock, StockChange, Notification, Prescription, PrescriptionItem, CommunityPost
from seed_demo import seed as seed_doctor, uid

async def seed():
    if len(settings.demo_password) < 12:
        raise RuntimeError("Set DEMO_PASSWORD (12+ characters) or run python init_local_env.py first.")
    await seed_doctor()
    password_hash = passwords.hash(settings.demo_password)
    async with SessionFactory.begin() as session:
        await session.execute(text("SELECT pg_advisory_xact_lock(726194082)"))
        async def add(model, key, **values):
            await session.execute(insert(model).values(id=uid(model.__tablename__, key), **values).on_conflict_do_nothing())
        regions = list(await session.scalars(select(Region).order_by(Region.name)))
        medicines = list(await session.scalars(select(Medicine).order_by(Medicine.code)))
        primary = await session.scalar(select(Doctor).where(Doctor.code == "demo-doctor"))
        doctor_ids = [primary.id]
        for i, (first, last, specialty) in enumerate([("Amira", "Jaziri", "Médecine générale"), ("Walid", "Fakhfakh", "Médecine interne")], 2):
            key = f"demo-doctor-{i}"
            doctor_id = uid("doctors", key)
            doctor_ids.append(doctor_id)
            await add(Doctor, key, code=key, first_name=first, last_name=last, specialty=specialty, reference_region_id=regions[i-2].id, professional_id=f"DEMO-MED-{i}")
            await add(DoctorRegion, key, doctor_id=doctor_id, region_id=regions[i-2].id)
        for i, doctor_id in enumerate(doctor_ids, 1):
            doctor = await session.get(Doctor, doctor_id)
            await add(User, f"doctor-{i}", email="medecin@example.com" if i == 1 else f"medecin{i}@example.com", password_hash=password_hash,
                role="doctor", first_name=doctor.first_name, last_name=doctor.last_name, doctor_id=doctor_id)
        for i, (first, last) in enumerate([("Rim", "Salhi"), ("Adel", "Messaoudi"), ("Salma", "Kefi"), ("Fares", "Zouari")]):
            key = f"PAT-2026-{110+i:04d}"
            patient_id = uid("patients", key)
            await add(Patient, key, code=key, first_name=first, last_name=last, date_of_birth=date(1975+i*5, 1, 1), doctor_id=doctor_ids[1+i//2])
            medicine = next(m for m in medicines if m.code == ("metformin" if i%2 == 0 else "amlodipine"))
            await add(PatientMedication, key, patient_id=patient_id, medicine_id=medicine.id)
            await add(PatientCondition, key, patient_id=patient_id, name="Dossier fictif de démonstration")
        patients = list(await session.scalars(select(Patient).where(Patient.doctor_id.in_(doctor_ids)).order_by(Patient.code)))
        for i, patient in enumerate(patients, 1):
            user_key = f"patient-{i}"
            await add(User, user_key, email="patient@example.com" if i == 1 else f"patient{i}@example.com", password_hash=password_hash,
                role="patient", first_name=patient.first_name, last_name=patient.last_name, patient_id=patient.id)
            rx_key = f"DEMO-RX-{patient.code}"
            await add(Prescription, rx_key, code=rx_key, doctor_id=patient.doctor_id, patient_id=patient.id, prescribed_at=date(2026,10,1), status="active")
            treatments = list(await session.scalars(select(PatientMedication).where(PatientMedication.patient_id == patient.id)))
            for treatment in treatments:
                await add(PrescriptionItem, f"{rx_key}/{treatment.medicine_id}", prescription_id=uid("prescriptions", rx_key),
                    medicine_id=treatment.medicine_id, instructions="Traitement fictif enregistré. Posologie non renseignée ; à vérifier avec le prescripteur.")
            await add(Notification, user_key, user_id=uid("users", user_key), kind="shortage", title="Disponibilité de vos traitements",
                message="Consultez les alertes liées à vos traitements. En cas de difficulté, contactez votre médecin ou votre pharmacie. Ne modifiez pas votre traitement seul.")
        for i in range(1, 6):
            key = f"demo-pharmacy-{i}"
            pharmacy_id = uid("pharmacies", key)
            region = next(r for r in regions if r.name == "Tunis") if i == 1 else regions[(i-2)%len(regions)]
            await add(Pharmacy, key, code=key, name=f"Pharmacie Démo {i}", address=f"{i} avenue de démonstration, {region.name}", license_number=f"DEMO-PH-{i}", region_id=region.id)
            demo_locations = {
                "tunis": (36.8065, 10.1815), "ariana": (36.8625, 10.1956),
                "sousse": (35.8256, 10.6084), "sfax": (34.7406, 10.7603),
                "nabeul": (36.4513, 10.7357), "monastir": (35.7770, 10.8262),
                "bizerte": (37.2744, 9.8739),
            }
            latitude, longitude = demo_locations.get(region.name.casefold(), (36.8065, 10.1815))
            await session.execute(update(Pharmacy).where(Pharmacy.code == key).values(
                latitude=latitude, longitude=longitude, city=region.name, location_verified=True))
            await add(User, key, email="pharmacie@example.com" if i == 1 else f"pharmacie{i}@example.com", password_hash=password_hash,
                role="pharmacy", first_name="Équipe", last_name=f"Pharmacie Démo {i}", pharmacy_id=pharmacy_id)
            for j, medicine in enumerate(medicines):
                quantity = (0 if i % 2 else 4) if medicine.code == "metformin" else (0, 6, 40, 70)[(i+j)%4]
                status = "out_of_stock" if quantity == 0 else "low" if quantity <= 10 else "available"
                stock_key = f"{key}/{medicine.code}"
                await add(PharmacyStock, stock_key, pharmacy_id=pharmacy_id, medicine_id=medicine.id, quantity=quantity, status=status)
                await session.execute(update(PharmacyStock).where(
                    PharmacyStock.pharmacy_id == pharmacy_id,
                    PharmacyStock.medicine_id == medicine.id).values(updated_at=func.now()))
                await add(StockChange, stock_key, pharmacy_id=pharmacy_id, medicine_id=medicine.id, user_id=uid("users", key), previous_quantity=0, quantity=quantity, status=status)
            await add(Notification, key, user_id=uid("users", key), kind="stock", title="Bienvenue dans votre espace pharmacie", message="Votre stock de démonstration est prêt. Actualisez les quantités pour déclarer la disponibilité.")
        for i in range(1,4):
            key = f"doctor-{i}"
            await add(Notification, key, user_id=uid("users", key), kind="shortage", title="Votre veille régionale", message="Consultez les alertes enregistrées et les patients concernés. Les scores sont des données de démonstration.")
        demo_reports = [
            ("patient-1", "metformin", "Sousse", "not_found", "Metformine 850 mg introuvable à Sousse depuis 3 jours."),
            ("patient-2", "insulin", "Tunis", "available", "Insuline disponible aujourd'hui dans ma région."),
            ("patient-3", "amlodipine", "Sfax", "low_stock", "Amlodipine 5 mg, fama ken chwaya fi pharmacie."),
            ("patient-4", "metformin", "Sousse", "not_found", "Metformine mahich mawjouda fi Sousse, lawwejt fi barcha pharmacies."),
        ]
        medicine_by_code = {medicine.code: medicine for medicine in medicines}
        for i, (author, med, region, kind, message) in enumerate(demo_reports, 1):
            medicine = medicine_by_code.get(med)
            if medicine:
                await add(CommunityPost, f"community-demo-{i}", user_id=uid("users", author), medicine_id=medicine.id,
                    region=region, post_type=kind, text=message)
    await engine.dispose()
    print("PFA seed complete: 3 doctors, 5 pharmacies, 12 patients; existing records preserved.")

if __name__ == "__main__":
    asyncio.run(seed())
