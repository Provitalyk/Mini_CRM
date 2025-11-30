Установите зависимости: 

pip install -r requirements.txt

Запуск сервера:

uvicorn main:app --reload

Swagger UI по адресу: http://127.0.0.1:8000/docs

Модель данных:

Lead — лид. Идентификатор: external_id (телефон/email)
Operator — оператор. Поля: name, is_active, load_limit (максимум обращений)
Source — источник или бот (например Telegram)
SourceOperatorConfig — связь источника и оператора с весом (weight)
Contact — обращение лида. Связывает Lead, Source и Operator

Примеры запросов:

bash
curl -X POST "http://127.0.0.1:8000/contacts/" \
     -H "Content-Type: application/json" \
     -d '{
       "lead_external_id": "client123",
       "source_name": "Telegram",
       "details": "Интересует услуга X"
     }'

Ответ:

json
{
  "id": 1,
  "lead_id": 1,
  "source_id": 1,
  "operator_id": 2,
  "details": "Интересует услуга X"
}


Технологии:

Python 3.12.7
FastAPI
SQLAlchemy (sync)
SQLite
Pydantic