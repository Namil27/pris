from sqlalchemy import Column, Integer, String, Text, ForeignKey, Numeric, Date, DateTime
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship

from src.db import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    email = Column(String(255), unique=True, nullable=False, index=True)
    password_hash = Column(Text, nullable=False)
    created_at = Column(DateTime, server_default=func.now())

    properties = relationship("Property", back_populates="user", cascade="all, delete")


class Property(Base):
    __tablename__ = "properties"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    name = Column(String(150), nullable=False)
    type = Column(String(20), nullable=False)  # home / business
    address = Column(Text, nullable=True)
    area_m2 = Column(Numeric(10, 2), nullable=True)
    created_at = Column(DateTime, server_default=func.now())

    user = relationship("User", back_populates="properties")
    readings = relationship("EnergyReading", back_populates="property", cascade="all, delete")
    recommendations = relationship("LLMRecommendation", back_populates="property", cascade="all, delete")
    assessments = relationship("RenewableAssessment", back_populates="property", cascade="all, delete")


class EnergyReading(Base):
    __tablename__ = "energy_readings"

    id = Column(Integer, primary_key=True, index=True)
    property_id = Column(Integer, ForeignKey("properties.id", ondelete="CASCADE"), nullable=False)
    reading_date = Column(Date, nullable=False)
    consumption_kwh = Column(Numeric(10, 2), nullable=False)
    cost = Column(Numeric(10, 2), nullable=True)
    source_type = Column(String(20), nullable=False, default="grid")  # grid / solar / mixed
    created_at = Column(DateTime, server_default=func.now())

    property = relationship("Property", back_populates="readings")


class LLMRecommendation(Base):
    __tablename__ = "llm_recommendations"

    id = Column(Integer, primary_key=True, index=True)
    property_id = Column(Integer, ForeignKey("properties.id", ondelete="CASCADE"), nullable=False)
    summary = Column(Text, nullable=False)
    recommendations_text = Column(Text, nullable=False)
    estimated_saving_percent = Column(Numeric(5, 2), nullable=True)
    created_at = Column(DateTime, server_default=func.now())

    property = relationship("Property", back_populates="recommendations")


class RenewableAssessment(Base):
    __tablename__ = "renewable_assessments"

    id = Column(Integer, primary_key=True, index=True)
    property_id = Column(Integer, ForeignKey("properties.id", ondelete="CASCADE"), nullable=False)
    avg_monthly_kwh = Column(Numeric(10, 2), nullable=False)
    installation_cost = Column(Numeric(12, 2), nullable=False)
    estimated_monthly_saving = Column(Numeric(10, 2), nullable=False)
    payback_months = Column(Integer, nullable=False)
    llm_conclusion = Column(Text, nullable=True)
    created_at = Column(DateTime, server_default=func.now())

    property = relationship("Property", back_populates="assessments")
