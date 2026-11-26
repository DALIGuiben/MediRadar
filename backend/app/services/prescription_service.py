from sqlalchemy import select
from app.models.platform import Prescription, PrescriptionItem

def active_treatments():
    """Relational source for current use; completed/cancelled prescriptions are excluded."""
    return select(Prescription.patient_id.label("patient_id"), PrescriptionItem.medicine_id.label("medicine_id")).join(
        PrescriptionItem, PrescriptionItem.prescription_id == Prescription.id
    ).where(Prescription.status == "active").distinct().subquery()
