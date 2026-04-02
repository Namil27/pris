from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from fastapi.middleware.cors import CORSMiddleware
from src.db import get_db
from src import schemas, crud

app = FastAPI(title="EnergyWise MVP")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def root():
    return {"message": "EnergyWise backend is running"}


# AUTH
@app.post("/auth/register", response_model=schemas.UserOut)
def register(user: schemas.UserCreate, db: Session = Depends(get_db)):
    created_user = crud.create_user(db, user)
    if not created_user:
        raise HTTPException(status_code=400, detail="Пользователь с таким email уже существует")
    return created_user


@app.post("/auth/login", response_model=schemas.UserOut)
def login(user: schemas.UserLogin, db: Session = Depends(get_db)):
    db_user = crud.login_user(db, user)
    if not db_user:
        raise HTTPException(status_code=401, detail="Неверный email или пароль")
    return db_user


@app.get("/users/{user_id}", response_model=schemas.UserOut)
def get_user(user_id: int, db: Session = Depends(get_db)):
    user = crud.get_user_by_id(db, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="Пользователь не найден")
    return user


# PROPERTIES
@app.post("/properties", response_model=schemas.PropertyOut)
def create_property(property_data: schemas.PropertyCreate, db: Session = Depends(get_db)):
    created_property = crud.create_property(db, property_data)
    if not created_property:
        raise HTTPException(status_code=404, detail="Пользователь не найден")
    return created_property


@app.get("/properties", response_model=list[schemas.PropertyOut])
def get_all_properties(db: Session = Depends(get_db)):
    return crud.get_all_properties(db)


@app.get("/properties/{property_id}", response_model=schemas.PropertyOut)
def get_property(property_id: int, db: Session = Depends(get_db)):
    property_obj = crud.get_property_by_id(db, property_id)
    if not property_obj:
        raise HTTPException(status_code=404, detail="Объект не найден")
    return property_obj


@app.get("/users/{user_id}/properties", response_model=list[schemas.PropertyOut])
def get_user_properties(user_id: int, db: Session = Depends(get_db)):
    user = crud.get_user_by_id(db, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="Пользователь не найден")
    return crud.get_properties_by_user(db, user_id)


# READINGS
@app.post("/readings", response_model=schemas.EnergyReadingOut)
def create_reading(reading_data: schemas.EnergyReadingCreate, db: Session = Depends(get_db)):
    reading = crud.create_energy_reading(db, reading_data)
    if not reading:
        raise HTTPException(status_code=404, detail="Объект не найден")
    return reading


@app.get("/properties/{property_id}/readings", response_model=list[schemas.EnergyReadingOut])
def get_property_readings(property_id: int, db: Session = Depends(get_db)):
    property_obj = crud.get_property_by_id(db, property_id)
    if not property_obj:
        raise HTTPException(status_code=404, detail="Объект не найден")
    return crud.get_readings_by_property(db, property_id)


# ANALYTICS
@app.get("/properties/{property_id}/stats")
def get_property_stats(property_id: int, db: Session = Depends(get_db)):
    stats = crud.get_property_stats(db, property_id)
    if not stats:
        raise HTTPException(status_code=404, detail="Объект не найден")
    return stats


# MOCK LLM
@app.post("/recommendations", response_model=schemas.RecommendationOut)
def create_recommendation(data: schemas.RecommendationCreate, db: Session = Depends(get_db)):
    recommendation = crud.generate_mock_recommendation(db, data.property_id)
    if not recommendation:
        raise HTTPException(status_code=404, detail="Объект не найден")
    return recommendation


@app.get("/properties/{property_id}/recommendations", response_model=list[schemas.RecommendationListOut])
def get_recommendations(property_id: int, db: Session = Depends(get_db)):
    property_obj = crud.get_property_by_id(db, property_id)
    if not property_obj:
        raise HTTPException(status_code=404, detail="Объект не найден")
    return crud.get_recommendations_by_property(db, property_id)


# RENEWABLE
@app.post("/renewable-assessments", response_model=schemas.RenewableAssessmentOut)
def create_assessment(data: schemas.RenewableAssessmentCreate, db: Session = Depends(get_db)):
    assessment = crud.create_renewable_assessment(db, data)
    if not assessment:
        raise HTTPException(status_code=404, detail="Объект не найден")
    return assessment


@app.get("/properties/{property_id}/renewable-assessments", response_model=list[schemas.RenewableAssessmentListOut])
def get_assessments(property_id: int, db: Session = Depends(get_db)):
    property_obj = crud.get_property_by_id(db, property_id)
    if not property_obj:
        raise HTTPException(status_code=404, detail="Объект не найден")
    return crud.get_assessments_by_property(db, property_id)
