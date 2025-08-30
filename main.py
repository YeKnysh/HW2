"""
Домашнее задание 2 (Python Advanced · Pydantic v2)

Задачи:
1) Создать модели данных User и Address.
2) Сделать валидацию полей (имя, возраст, email, адрес).
3) Добавить проверку: если is_employed = true, возраст ≥ 18.
4) Проверить несколько JSON-примеров.

ВНИМАНИЕ: используем синтаксис Pydantic v2:
- model_validate_json / model_dump / model_dump_json
- field_validator / model_validator
"""

from pydantic import BaseModel, EmailStr, field_validator, model_validator, constr
import json


# ------- Модель адреса -------
class Address(BaseModel):
    city: constr(min_length=2)       # строка минимум 2 символа
    street: constr(min_length=2)     # строка минимум 2 символа
    house_number: int                # положительное число

    @field_validator("house_number")
    @classmethod
    def positive_house_number(cls, v: int) -> int:
        if v <= 0:
            raise ValueError("Номер дома должен быть положительным")
        return v


# ------- Модель пользователя -------
class User(BaseModel):
    name: constr(min_length=2)       # только буквы, минимум 2 символа (доп. проверка ниже)
    age: int                         # от 0 до 120
    email: EmailStr                  # валидный email (нужен пакет email-validator)
    is_employed: bool
    address: Address                 # вложенная модель

    @field_validator("name")
    @classmethod
    def only_letters(cls, v: str) -> str:
        # Разрешим пробелы в сложных именах
        if not v.replace(" ", "").isalpha():
            raise ValueError("Имя должно содержать только буквы")
        return v

    @field_validator("age")
    @classmethod
    def age_range(cls, v: int) -> int:
        if v < 0 or v > 120:
            raise ValueError("Возраст должен быть от 0 до 120")
        return v

    @model_validator(mode="after")
    def check_employment_age(self):
        # Здесь доступны ВСЕ поля модели уже после их валидации
        if self.is_employed and self.age < 18:
            raise ValueError("Если пользователь работает, возраст должен быть ≥ 18")
        return self


# ------- Функция обработки JSON -------
def process_user_json(json_string: str):
    """
    Принимает JSON-строку, валидирует её как User.
    Если всё ок — возвращает красиво отформатированный JSON (UTF-8).
    Если ошибка — печатает сообщение и возвращает None.
    """
    try:
        # Pydantic v2: вместо parse_raw используем model_validate_json
        user = User.model_validate_json(json_string)

        print("✅ Валидация прошла успешно")
        # model_dump -> dict; затем красиво сериализуем с ensure_ascii=False
        return json.dumps(user.model_dump(), indent=4, ensure_ascii=False)

    except Exception as e:
        print("❌ Ошибка валидации:", e)
        return None


# ------- Примеры JSON -------
valid_json = """
{
    "name": "John Doe",
    "age": 30,
    "email": "john.doe@example.com",
    "is_employed": true,
    "address": {
        "city": "New York",
        "street": "5th Avenue",
        "house_number": 123
    }
}
"""

invalid_json_age = """
{
    "name": "Mike",
    "age": 15,
    "email": "mike@example.com",
    "is_employed": true,
    "address": {
        "city": "LA",
        "street": "Main",
        "house_number": 10
    }
}
"""


# ------- Тестовый запуск -------
if __name__ == "__main__":
    print("=== Корректный пользователь ===")
    print(process_user_json(valid_json))

    print("\n=== Ошибка: возраст < 18, но работает ===")
    print(process_user_json(invalid_json_age))
