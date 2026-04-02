from datetime import date, timedelta
from decimal import Decimal

from src.db import SessionLocal
from src import models
from src.crud import hash_password


def seed():
    db = SessionLocal()

    try:
        # если уже есть пользователи — не дублируем сиды
        if db.query(models.User).first():
            print("База уже заполнена.")
            return

        # users
        user1 = models.User(
            name="Никита",
            email="nikita@test.com",
            password_hash=hash_password("123456"),
        )
        user2 = models.User(
            name="Иван",
            email="ivan@test.com",
            password_hash=hash_password("123456"),
        )

        db.add_all([user1, user2])
        db.commit()

        db.refresh(user1)
        db.refresh(user2)

        # properties
        property1 = models.Property(
            user_id=user1.id,
            name="Квартира на Невском",
            type="home",
            address="Санкт-Петербург",
            area_m2=Decimal("54.50"),
        )
        property2 = models.Property(
            user_id=user1.id,
            name="Офис на Петроградке",
            type="business",
            address="Санкт-Петербург",
            area_m2=Decimal("120.00"),
        )
        property3 = models.Property(
            user_id=user2.id,
            name="Дом в Ленобласти",
            type="home",
            address="Ленинградская область",
            area_m2=Decimal("95.00"),
        )

        db.add_all([property1, property2, property3])
        db.commit()

        db.refresh(property1)
        db.refresh(property2)
        db.refresh(property3)

        # energy_readings
        readings = []
        start_date = date(2026, 3, 20)

        home_values = [18.5, 19.2, 17.8, 20.1, 18.9, 19.7, 21.0]
        office_values = [45.0, 47.5, 44.2, 49.1, 46.8, 48.3, 50.0]
        house_values = [25.0, 24.5, 26.1, 27.0, 25.8, 24.9, 26.4]

        for i in range(7):
            readings.append(
                models.EnergyReading(
                    property_id=property1.id,
                    reading_date=start_date + timedelta(days=i),
                    consumption_kwh=Decimal(str(home_values[i])),
                    cost=Decimal(str(round(home_values[i] * 6.4, 2))),
                    source_type="grid",
                )
            )
            readings.append(
                models.EnergyReading(
                    property_id=property2.id,
                    reading_date=start_date + timedelta(days=i),
                    consumption_kwh=Decimal(str(office_values[i])),
                    cost=Decimal(str(round(office_values[i] * 6.8, 2))),
                    source_type="mixed",
                )
            )
            readings.append(
                models.EnergyReading(
                    property_id=property3.id,
                    reading_date=start_date + timedelta(days=i),
                    consumption_kwh=Decimal(str(house_values[i])),
                    cost=Decimal(str(round(house_values[i] * 6.1, 2))),
                    source_type="grid",
                )
            )

        db.add_all(readings)
        db.commit()

        # recommendations
        rec1 = models.LLMRecommendation(
            property_id=property1.id,
            summary="Есть небольшой потенциал снижения расходов.",
            recommendations_text=(
                "1. Сместить часть потребления на непиковые часы.\n"
                "2. Проверить освещение.\n"
                "3. Следить за пиковыми днями."
            ),
            estimated_saving_percent=Decimal("5.00"),
        )

        rec2 = models.LLMRecommendation(
            property_id=property2.id,
            summary="Офис потребляет заметно больше среднего.",
            recommendations_text=(
                "1. Оптимизировать работу освещения и кондиционирования.\n"
                "2. Отключать часть оборудования вне рабочего времени.\n"
                "3. Рассмотреть частичное покрытие нагрузки ВИЭ."
            ),
            estimated_saving_percent=Decimal("10.00"),
        )

        db.add_all([rec1, rec2])
        db.commit()

        # renewable assessments
        assessment1 = models.RenewableAssessment(
            property_id=property1.id,
            avg_monthly_kwh=Decimal("560.00"),
            installation_cost=Decimal("180000.00"),
            estimated_monthly_saving=Decimal("140.00"),
            payback_months=1285,
            llm_conclusion="Окупаемость слишком длинная для базового сценария.",
        )

        assessment2 = models.RenewableAssessment(
            property_id=property2.id,
            avg_monthly_kwh=Decimal("1450.00"),
            installation_cost=Decimal("250000.00"),
            estimated_monthly_saving=Decimal("362.50"),
            payback_months=689,
            llm_conclusion="Для бизнеса установка может быть интереснее при росте тарифов.",
        )

        db.add_all([assessment1, assessment2])
        db.commit()

        print("Тестовые данные успешно добавлены.")

    finally:
        db.close()


if __name__ == "__main__":
    seed()
