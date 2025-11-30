from typing import Optional
from sqlalchemy.orm import Session
from models import Lead, Operator, Source, SourceOperatorConfig, Contact
from schemas import ContactOut
import random


def get_or_create_lead(db: Session, external_id: str) -> Lead:
    lead = db.query(Lead).filter(Lead.external_id == external_id).first()
    if not lead:
        lead = Lead(external_id=external_id)
        db.add(lead)
        db.commit()
        db.refresh(lead)
    return lead

def get_source(db: Session, name: str) -> Source:
    return db.query(Source).filter(Source.name == name).first()

def get_available_operators(db: Session, source_id: int) -> list[Operator]:
    configs = db.query(SourceOperatorConfig).filter(
        SourceOperatorConfig.source_id == source_id
    ).all()
    available = []
    for config in configs:
        op = config.operator
        if op.is_active:
            current_load = db.query(Contact).filter(
                Contact.operator_id == op.id,
                Contact.operator_id != None
            ).count()
            if current_load < op.load_limit:
                available.append((op, config.weight))
    return available

def assign_operator(db: Session, lead_id: int, source_id: int) -> Optional[Operator]:
    available = get_available_operators(db, source_id)
    if not available:
        return None

    # Взвешенный случайный выбор
    operators, weights = zip(*available)
    total = sum(weights)
    normalized = [w / total for w in weights]
    chosen = random.choices(operators, weights=normalized, k=1)[0]
    return chosen

def create_contact(
    db: Session,
    lead_external_id: str,
    source_name: str,
    details: str
) -> ContactOut:
    lead = get_or_create_lead(db, lead_external_id)
    source = get_source(db, source_name)
    if not source:
        raise ValueError(f"Source {source_name} not found")

    operator = assign_operator(db, lead.id, source.id)

    contact = Contact(
        lead_id=lead.id,
        source_id=source.id,
        operator_id=operator.id if operator else None,
        details=details
    )
    db.add(contact)
    db.commit()
    db.refresh(contact)

    return ContactOut.from_orm(contact)
