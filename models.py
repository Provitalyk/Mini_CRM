from sqlalchemy import Column, Integer, String, Boolean, ForeignKey, Float
from sqlalchemy.orm import relationship
from database import Base

class Lead(Base):
    __tablename__ = "leads"
    id = Column(Integer, primary_key=True, index=True)
    external_id = Column(String, unique=True, index=True)  # например, телефон/email
    contacts = relationship("Contact", back_populates="lead")

class Operator(Base):
    __tablename__ = "operators"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    is_active = Column(Boolean, default=True)
    load_limit = Column(Integer, default=5)
    contacts = relationship("Contact", back_populates="operator")
    source_configs = relationship("SourceOperatorConfig", back_populates="operator")

class Source(Base):
    __tablename__ = "sources"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True)
    configs = relationship("SourceOperatorConfig", back_populates="source")
    contacts = relationship("Contact", back_populates="source")

class SourceOperatorConfig(Base):
    __tablename__ = "source_operator_configs"
    id = Column(Integer, primary_key=True, index=True)
    source_id = Column(Integer, ForeignKey("sources.id"))
    operator_id = Column(Integer, ForeignKey("operators.id"))
    weight = Column(Float, default=1.0)
    source = relationship("Source", back_populates="configs")
    operator = relationship("Operator", back_populates="source_configs")

class Contact(Base):
    __tablename__ = "contacts"
    id = Column(Integer, primary_key=True, index=True)
    lead_id = Column(Integer, ForeignKey("leads.id"))
    source_id = Column(Integer, ForeignKey("sources.id"))
    operator_id = Column(Integer, ForeignKey("operators.id"), nullable=True)
    details = Column(String)  # доп. данные обращения
    lead = relationship("Lead", back_populates="contacts")
    source = relationship("Source", back_populates="contacts")
    operator = relationship("Operator", back_populates="contacts")
