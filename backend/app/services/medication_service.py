from sqlmodel import Session, select

from app.schemas.medication import Medication


def list_medications(session: Session) -> list[Medication]:
    return list(session.exec(select(Medication)).all())


def create_medication(session: Session, medication: Medication) -> Medication:
    session.add(medication)
    session.commit()
    session.refresh(medication)
    return medication