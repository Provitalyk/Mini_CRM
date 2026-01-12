from typing import Optional
from sqlalchemy.orm import Session
from models import Lead, Operator, Source, SourceOperatorConfig, Contact
from schemas import ContactOut
import random


def get_or_create_lead(db: Session, external_id: str) -> Lead:
     """
    Получает лид по external_id или создаёт новый, если не найден.
    Параметры:
        db (Session): сессия БД
        external_id (str): внешний идентификатор лида
    Возвращает:
        Объект Lead (найденный или созданный)
    """
    lead = db.query(Lead).filter(Lead.external_id == external_id).first()
    if not lead:
        lead = Lead(external_id=external_id)
        db.add(lead)
        db.commit()
        db.refresh(lead)
    return lead

def get_source(db: Session, name: str) -> Source:
     """
    Находит источник по имени.
    Параметры:
        db (Session): сессия БД
        name (str): название источника
    Возвращает:
        Объект Source (если найден) или None
    """
    return db.query(Source).filter(Source.name == name).first()

def get_available_operators(db: Session, source_id: int) -> list[Operator]:
    """
    Получает список доступных операторов для источника.
    Учитывает:
        - активность оператора (is_active)
        - текущую нагрузку (количество контактов)
        - лимит нагрузки (load_limit)
    Параметры:
        db (Session): сессия БД
        source_id (int): идентификатор источника
    Возвращает:
        Список кортежей (оператор, вес) для взвешенного выбора
    """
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
    """
    Назначает оператора для лида на основе взвешенного случайного выбора.
    Параметры:
        db (Session): сессия БД
        lead_id (int): идентификатор лида
        source_id (int): идентификатор источника
    Возвращает:
        Выбранного оператора (Operator) или None, если нет доступных
    """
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
    """
    Создаёт контакт, связывая лид, источник и оператора.
    Параметры:
        db (Session): сессия БД
        lead_external_id (str): внешний ID лида
        source_name (str): название источника
        details (str): детали контакта
    Возвращает:
        Сериализованный объект ContactOut
    Вызывает:
        ValueError, если источник не найден
    """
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
    db.add(contact)     # Добавляем контакт в сессию БД
    db.commit()         # Сохраняем изменения в БД
    db.refresh(contact) # Обновляем объект (получаем актуальный id и др.)
    
    # Сериализуем объект в формат ContactOut и возвращаем
    return ContactOut.from_orm(contact)
