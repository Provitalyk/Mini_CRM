from fastapi import FastAPI, HTTPException, Depends
from sqlalchemy.orm import Session
import database
from models import Base
from schemas import (
    LeadCreate, LeadOut, OperatorCreate, OperatorOut,
    SourceCreate, SourceOut, SourceOperatorConfigCreate,
    SourceOperatorConfigOut, ContactCreate, ContactOut
)
from services import create_contact, get_or_create_lead, get_source
import models


app = FastAPI()

# создаем таблицы, описанные в моделях SQLAlchemy (Base)
Base.metadata.create_all(bind=database.engine)

# Управление сессией БД
def get_db():
    db = database.SessionLocal()
    try:
        yield db
    finally:
        db.close()
        
# Создание лида
@app.post("/leads/", response_model=LeadOut)
def create_lead(lead: LeadCreate, db: Session = Depends(get_db)):
    db_lead = get_or_create_lead(db, lead.external_id)
    return db_lead

# Получаем список лидов
@app.get("/leads/", response_model=list[LeadOut])
def read_leads(db: Session = Depends(get_db)):
    leads = db.query(Lead).all()
    return leads

# Создание оператора
@app.post("/operators/", response_model=OperatorOut)
def create_operator(operator: OperatorCreate, db: Session = Depends(get_db)):
    db_operator = Operator(**operator.dict())
    db.add(db_operator)
    db.commit()
    db.refresh(db_operator)
    return db_operator

# Получаем список операторов
@app.get("/operators/", response_model=list[OperatorOut])
def read_operators(db: Session = Depends(get_db)):
    operators = db.query(Operator).all()
    return operators

# Обновляем оператора
@app.put("/operators/{operator_id}", response_model=OperatorOut)
def update_operator(
        operator_id: int,
        operator: OperatorCreate,
        db: Session = Depends(get_db)
):
    db_operator = db.query(Operator).filter(Operator.id == operator_id).first()
    if not db_operator:
        raise HTTPException(status_code=404, detail="Operator not found")
    for key, value in operator.dict().items():
        setattr(db_operator, key, value)
    db.commit()
    db.refresh(db_operator)
    return db_operator

# Создаем источник
@app.post("/sources/", response_model=SourceOut)
def create_source(source: SourceCreate, db: Session = Depends(get_db)):
    db_source = Source(**source.dict())
    db.add(db_source)
    db.commit()
    db.refresh(db_source)
    return db_source

# Получаем список источников
@app.get("/sources/", response_model=list[SourceOut])
def read_sources(db: Session = Depends(get_db)):
    sources = db.query(Source).all()
    return sources

# Для связи источника с оператором
@app.post("/source-operator-configs/", response_model=SourceOperatorConfigOut)
def create_source_operator_config(
        config: SourceOperatorConfigCreate,
        db: Session = Depends(get_db)
):
    # Проверка существования source и operator
    source = db.query(Source).filter(Source.id == config.source_id).first()
    operator = db.query(Operator).filter(Operator.id == config.operator_id).first()
    if not source or not operator:
        raise HTTPException(status_code=404, detail="Source or Operator not found")

    db_config = SourceOperatorConfig(**config.dict())
    db.add(db_config)
    db.commit()
    db.refresh(db_config)
    return db_config

# Получаем список конфигураций
@app.get("/source-operator-configs/", response_model=list[SourceOperatorConfigOut])
def read_source_operator_configs(db: Session = Depends(get_db)):
    configs = db.query(SourceOperatorConfig).all()
    return configs

# Создаем контакт
@app.post("/contacts/", response_model=ContactOut)
def create_contact_endpoint(
        contact: ContactCreate,
        db: Session = Depends(get_db)
):
    try:
        result = create_contact(
            db=db,
            lead_external_id=contact.lead_external_id,
            source_name=contact.source_name,
            details=contact.details
        )
        return result
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

# Получаем список всех контактов
@app.get("/contacts/", response_model=list[ContactOut])
def read_contacts(db: Session = Depends(get_db)):
    contacts = db.query(Contact).all()
    return contacts

# Получаем контакты, привязанные к указанному лиду
@app.get("/contacts/by-lead/{lead_id}", response_model=list[ContactOut])
def read_contacts_by_lead(lead_id: int, db: Session = Depends(get_db)):
    contacts = db.query(Contact).filter(Contact.lead_id == lead_id).all()
    return contacts

# Получаем контакты, привязанные к указанному оператору
@app.get("/contacts/by-operator/{operator_id}", response_model=list[ContactOut])
def read_contacts_by_operator(operator_id: int, db: Session = Depends(get_db)):
    contacts = db.query(Contact).filter(Contact.operator_id == operator_id).all()
    return contacts
