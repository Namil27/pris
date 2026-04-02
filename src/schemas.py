from datetime import date, datetime
from decimal import Decimal
from typing import Optional, Literal

from pydantic import BaseModel, EmailStr


class UserCreate(BaseModel):
    name: str
    email: EmailStr
    password: str


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserOut(BaseModel):
    id: int
    name: str
    email: EmailStr
    created_at: datetime

    model_config = {"from_attributes": True}


class PropertyCreate(BaseModel):
    user_id: int
    name: str
    type: Literal["home", "business"]
    address: Optional[str] = None
    area_m2: Optional[Decimal] = None


class PropertyOut(BaseModel):
    id: int
    user_id: int
    name: str
    type: str
    address: Optional[str] = None
    area_m2: Optional[Decimal] = None

    model_config = {"from_attributes": True}


class EnergyReadingCreate(BaseModel):
    property_id: int
    reading_date: date
    consumption_kwh: Decimal
    cost: Optional[Decimal] = None
    source_type: Literal["grid", "solar", "mixed"] = "grid"


class EnergyReadingOut(BaseModel):
    id: int
    property_id: int
    reading_date: date
    consumption_kwh: Decimal
    cost: Optional[Decimal] = None
    source_type: str

    model_config = {"from_attributes": True}


class RecommendationCreate(BaseModel):
    property_id: int


class RecommendationOut(BaseModel):
    id: int
    property_id: int
    summary: str
    recommendations_text: str
    estimated_saving_percent: Optional[Decimal] = None

    model_config = {"from_attributes": True}


class RecommendationListOut(BaseModel):
    id: int
    property_id: int
    summary: str
    recommendations_text: str
    estimated_saving_percent: Optional[Decimal] = None
    created_at: datetime

    model_config = {"from_attributes": True}


class RenewableAssessmentCreate(BaseModel):
    property_id: int
    avg_monthly_kwh: Decimal
    installation_cost: Decimal


class RenewableAssessmentOut(BaseModel):
    id: int
    property_id: int
    avg_monthly_kwh: Decimal
    installation_cost: Decimal
    estimated_monthly_saving: Decimal
    payback_months: int
    llm_conclusion: Optional[str] = None

    model_config = {"from_attributes": True}


class RenewableAssessmentListOut(BaseModel):
    id: int
    property_id: int
    avg_monthly_kwh: Decimal
    installation_cost: Decimal
    estimated_monthly_saving: Decimal
    payback_months: int
    llm_conclusion: Optional[str] = None
    created_at: datetime

    model_config = {"from_attributes": True}


class PropertyStatsOut(BaseModel):
    property_id: int
    total_kwh: Decimal | int
    avg_kwh: Decimal | int
    total_cost: Decimal | int
    readings_count: int
