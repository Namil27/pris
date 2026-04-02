import os
import hashlib
import binascii
from decimal import Decimal
from sqlalchemy.orm import Session
from sqlalchemy import select

from src import models, schemas


def hash_password(password: str) -> str:
    salt = os.urandom(16)
    pwdhash = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 100_000)
    return binascii.hexlify(salt).decode() + ":" + binascii.hexlify(pwdhash).decode()


def verify_password(password: str, stored_password: str) -> bool:
    salt_hex, hash_hex = stored_password.split(":")
    salt = binascii.unhexlify(salt_hex.encode())
    pwdhash = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 100_000)
    return binascii.hexlify(pwdhash).decode() == hash_hex


def get_user_by_id(db: Session, user_id: int):
    return db.scalar(select(models.User).where(models.User.id == user_id))


def get_user_by_email(db: Session, email: str):
    return db.scalar(select(models.User).where(models.User.email == email))


def create_user(db: Session, user: schemas.UserCreate):
    existing_user = get_user_by_email(db, user.email)
    if existing_user:
        return None

    db_user = models.User(
        name=user.name,
        email=user.email,
        password_hash=hash_password(user.password),
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user


def login_user(db: Session, login_data: schemas.UserLogin):
    user = get_user_by_email(db, login_data.email)
    if not user:
        return None
    if not verify_password(login_data.password, user.password_hash):
        return None
    return user


def get_property_by_id(db: Session, property_id: int):
    return db.scalar(select(models.Property).where(models.Property.id == property_id))


def get_all_properties(db: Session):
    return db.scalars(select(models.Property)).all()


def create_property(db: Session, property_data: schemas.PropertyCreate):
    user = get_user_by_id(db, property_data.user_id)
    if not user:
        return None

    db_property = models.Property(**property_data.model_dump())
    db.add(db_property)
    db.commit()
    db.refresh(db_property)
    return db_property


def get_properties_by_user(db: Session, user_id: int):
    return db.scalars(
        select(models.Property).where(models.Property.user_id == user_id)
    ).all()


def create_energy_reading(db: Session, reading_data: schemas.EnergyReadingCreate):
    property_obj = get_property_by_id(db, reading_data.property_id)
    if not property_obj:
        return None

    db_reading = models.EnergyReading(**reading_data.model_dump())
    db.add(db_reading)
    db.commit()
    db.refresh(db_reading)
    return db_reading


def get_readings_by_property(db: Session, property_id: int):
    return db.scalars(
        select(models.EnergyReading).where(models.EnergyReading.property_id == property_id)
    ).all()


def get_property_stats(db: Session, property_id: int):
    property_obj = get_property_by_id(db, property_id)
    if not property_obj:
        return None

    readings = get_readings_by_property(db, property_id)
    if not readings:
        return {
            "property_id": property_id,
            "total_kwh": 0,
            "avg_kwh": 0,
            "total_cost": 0,
            "readings_count": 0,
        }

    total_kwh = sum(Decimal(r.consumption_kwh) for r in readings)
    total_cost = sum(Decimal(r.cost or 0) for r in readings)
    avg_kwh = total_kwh / len(readings)

    return {
        "property_id": property_id,
        "total_kwh": round(total_kwh, 2),
        "avg_kwh": round(avg_kwh, 2),
        "total_cost": round(total_cost, 2),
        "readings_count": len(readings),
    }


def generate_mock_recommendation(db: Session, property_id: int):
    property_obj = get_property_by_id(db, property_id)
    if not property_obj:
        return None

    stats = get_property_stats(db, property_id)
    total_kwh = Decimal(stats["total_kwh"])
    avg_kwh = Decimal(stats["avg_kwh"])

    if total_kwh == 0:
        summary = "Недостаточно данных для анализа."
        recommendations_text = "Загрузите хотя бы несколько показаний энергопотребления."
        saving_percent = Decimal("0.00")
    else:
        summary = "Обнаружен потенциал для снижения энергопотребления."
        recommendations_text = (
            "1. Перенести часть нагрузки на непиковые часы.\n"
            "2. Проверить освещение и заменить лампы на LED.\n"
            "3. Контролировать оборудование с высоким средним потреблением."
        )
        saving_percent = Decimal("10.00") if avg_kwh > 20 else Decimal("5.00")

    recommendation = models.LLMRecommendation(
        property_id=property_id,
        summary=summary,
        recommendations_text=recommendations_text,
        estimated_saving_percent=saving_percent,
    )
    db.add(recommendation)
    db.commit()
    db.refresh(recommendation)
    return recommendation


def get_recommendations_by_property(db: Session, property_id: int):
    return db.scalars(
        select(models.LLMRecommendation).where(models.LLMRecommendation.property_id == property_id)
    ).all()


def create_renewable_assessment(db: Session, data: schemas.RenewableAssessmentCreate):
    property_obj = get_property_by_id(db, data.property_id)
    if not property_obj:
        return None

    estimated_monthly_saving = data.avg_monthly_kwh * Decimal("0.25")
    if estimated_monthly_saving > 0:
        payback_months = int(data.installation_cost / estimated_monthly_saving)
    else:
        payback_months = 0

    if payback_months == 0:
        conclusion = "Недостаточно данных для оценки."
    elif payback_months <= 60:
        conclusion = "Установка может быть экономически оправдана."
    else:
        conclusion = "Окупаемость слишком длинная для ультра-MVP оценки."

    assessment = models.RenewableAssessment(
        property_id=data.property_id,
        avg_monthly_kwh=data.avg_monthly_kwh,
        installation_cost=data.installation_cost,
        estimated_monthly_saving=estimated_monthly_saving,
        payback_months=payback_months,
        llm_conclusion=conclusion,
    )
    db.add(assessment)
    db.commit()
    db.refresh(assessment)
    return assessment


def get_assessments_by_property(db: Session, property_id: int):
    return db.scalars(
        select(models.RenewableAssessment).where(models.RenewableAssessment.property_id == property_id)
    ).all()
