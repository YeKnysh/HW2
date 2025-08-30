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

## ✅ Сверка: «ТЗ → Реализация → Проверка»

| Требование из ТЗ | Реализация в `main.py` | Где/как проверяется |
|---|---|---|
| Address: `city ≥ 2`, `street ≥ 3`, `house_number > 0` | `class Address(BaseModel)` + `constr(min_length=2/3)`, `positive_house_number` | Пример `invalid_json_short_street` (улица короче 3), валидные кейсы |
| User: `name` (только буквы) ≥ 2 | `constr(min_length=2)` + валидатор `only_letters` (допускает пробелы, остальное — буквы) | Любой пример с именем; при цифрах/символах — ошибка |
| User: `age 0..120` | Валидатор `age_range` | Любой пример c неверным возрастом вызовет ошибку |
| User: `email` валидный | `EmailStr` (требует пакет `email-validator`) | Примеры с неправильным email — ошибка |
| User: `is_employed` булево | Поле `is_employed: bool` | Все примеры |
| User: `address` — вложенная | Поле `address: Address` | Все примеры |
| Кросс-валидация: если `is_employed=true`, то возраст **18..65** | `@model_validator(mode="after") -> check_employment_age` | `invalid_json_age_young` (15 лет), `invalid_json_age_old` (70 лет) |
| Функция: JSON → валидация → JSON | `process_user_json(json_string)` использует `User.model_validate_json` и `model_dump()` | Демонстрация в блоке `if __name__ == "__main__":` |
| Набор примеров: валидный и несколько невалидных | `valid_json`, `invalid_json_age_young`, `invalid_json_age_old`, `invalid_json_short_street` | Запуск `python main.py` печатает результат по каждому примеру |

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

---

## 📦 requirements.txt

~~~txt
pydantic==2.8.2
email-validator==2.2.0
~~~

*(При необходимости можешь добавить `pytest`/`Flask` сюда же.)*

---

## 🧹 .gitignore

~~~gitignore
# venv
.venv/

# Python cache
__pycache__/
*.pyc
*.pyo

# Editors/IDE
.vscode/
.idea/

# OS
.DS_Store
Thumbs.db
~~~

---

## ⬆️ Публикация в GitHub

~~~bash
git init
git add .
git commit -m "HW2: Pydantic v2 user registration + README"
git branch -M main
git remote add origin https://github.com/<your-username>/HW2.git
git push -u origin main
~~~

---

## 📝 Заметки по валидации имени

Валидатор `only_letters` допускает **пробелы** внутри имени, но **только буквы** (после удаления пробелов проверка `isalpha()`).  
Если нужно разрешить дефисы/апострофы (например, `Jean-Luc`, `O'Connor`) — добавь их в валидатор (регуляркой или дополнительной логикой).

---

## ✅ Итог

- Все пункты ТЗ реализованы в `main.py`.  
- Присутствует кросс-валидация возраста при `is_employed=true`.  
- Подготовлены валидные и невалидные примеры, демонстрируется успешная/ошибочная обработка.  
- Репозиторий готов для коммита и публикации.
