"""
Домашнее задание 2 (Python Advanced · Pydantic v2)

Требования из ТЗ:
- Address: city ≥ 2, street ≥ 3, house_number > 0
- User: name (только буквы) ≥ 2, age 0..120, email валидный, is_employed булево, address — вложенная модель
- Кастомная проверка: если is_employed = true, возраст ДОЛЖЕН быть в диапазоне 18..65 (включительно)
- Функция: принимает JSON → валидирует → при успехе сериализует обратно в JSON
- Набор тестов: успешный и несколько неуспешных кейсов
"""

from pydantic import BaseModel, EmailStr, field_validator, model_validator, constr
import json


# ------- Модель адреса -------
class Address(BaseModel):
    city: constr(min_length=2)        # минимум 2 символа
    street: constr(min_length=3)      # минимум 3 символа
    house_number: int                 # положительное число

    @field_validator("house_number")
    @classmethod
    def positive_house_number(cls, v: int) -> int:
        if v <= 0:
            raise ValueError("Номер дома должен быть положительным")
        return v


# ------- Модель пользователя -------
class User(BaseModel):
    name: constr(min_length=2)        # только буквы, минимум 2 символа
    age: int                          # 0..120
    email: EmailStr                   # валидный email (нужен пакет email-validator)
    is_employed: bool
    address: Address                  # вложенная модель

    @field_validator("name")
    @classmethod
    def only_letters(cls, v: str) -> str:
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
        # ИЗМЕНЕНО: если человек работает, возраст только 18..65 включительно
        if self.is_employed and not (18 <= self.age <= 65):
            raise ValueError("Если пользователь работает, возраст должен быть от 18 до 65 лет")
        return self


# ------- Функция обработки JSON -------
def process_user_json(json_string: str):
    """
    Принимает JSON-строку, валидирует её как User.
    Если всё ок — возвращает красиво отформатированный JSON (UTF-8).
    Если ошибка — печатает сообщение и возвращает None.
    """
    try:
        user = User.model_validate_json(json_string)  # v2: вместо parse_raw
        print("✅ Валидация прошла успешно")
        return json.dumps(user.model_dump(), indent=4, ensure_ascii=False)  # v2: model_dump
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

# Ошибка: работает и < 18
invalid_json_age_young = """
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

# НОВОЕ: Ошибка — работает и > 65
invalid_json_age_old = """
{
  "name": "Anna",
  "age": 70,
  "email": "anna@example.com",
  "is_employed": true,
  "address": {
    "city": "Kyiv",
    "street": "Khreshchatyk",
    "house_number": 1
  }
}
"""

# НОВОЕ: Ошибка — слишком короткая street (< 3)
invalid_json_short_street = """
{
  "name": "Bob",
  "age": 25,
  "email": "bob@example.com",
  "is_employed": false,
  "address": {
    "city": "LA",
    "street": "St",
    "house_number": 10
  }
}
"""


# ------- Тестовый запуск -------
if __name__ == "__main__":
    print("=== Корректный пользователь ===")
    print(process_user_json(valid_json))

    print("\n=== Ошибка: работает и < 18 ===")
    print(process_user_json(invalid_json_age_young))

    print("\n=== Ошибка: работает и > 65 ===")
    print(process_user_json(invalid_json_age_old))

    print("\n=== Ошибка: street короче 3 символов ===")
    print(process_user_json(invalid_json_short_street))
