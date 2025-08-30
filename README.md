# HW2 — Регистрация пользователя на Pydantic v2

Домашнее задание 2 (Python Advanced · Pydantic v2).

Реализована система регистрации пользователя с **валидацией входных данных**, обработкой **вложенной модели адреса** и **сериализацией обратно в JSON**. Используется синтаксис **Pydantic v2**: `model_validate_json`, `model_dump`, `@field_validator`, `@model_validator`.

---

## 📌 ТЗ (из условия ДЗ)

- **Address**:  
  `city` ≥ 2 символа, `street` ≥ 3 символа, `house_number` > 0.  
- **User**:  
  `name` — только буквы, ≥ 2 символа; `age` — 0..120; `email` — валидный; `is_employed` — булево; `address` — вложенная модель Address.  
- **Кастомная проверка**: если `is_employed = true`, возраст **обязан** быть в диапазоне 18..65 (включительно).  
- **Функция**: принимает JSON → валидирует → при успехе сериализует обратно в JSON.  
- **Набор тестов/примеров**: успешный и несколько неуспешных кейсов.

---

## 📂 Структура проекта

~~~
HW2/
├─ main.py          # основной код (модели, валидаторы, примеры JSON, тестовый запуск)
├─ README.md        # этот файл
├─ requirements.txt # зависимости (Pydantic v2 + email-validator)
└─ .gitignore       # исключения для репозитория
~~~

---



## 🛠 Установка и запуск

1) Создай и активируй виртуальное окружение:
~~~bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate
~~~

2) Установи зависимости:
~~~bash
pip install -r requirements.txt
~~~

> `EmailStr` использует пакет **email-validator** — он уже указан в `requirements.txt`.

3) Запусти скрипт:
~~~bash
python main.py
~~~

Ожидаемые сообщения в консоли:
- Для валидного JSON: строка `✅ Валидация прошла успешно` и красиво отформатированный JSON.  
- Для невалидных JSON: строка `❌ Ошибка валидации: ...` с пояснением (несоответствие возрасту/улице/имени/email и т.д.).

---

## 🧪 Примеры JSON (для проверки)

### Валидный
~~~json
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
~~~

### Невалидный — работает и < 18
~~~json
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
~~~

### Невалидный — работает и > 65
~~~json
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
~~~

### Невалидный — `street` короче 3 символов
~~~json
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
~~~


