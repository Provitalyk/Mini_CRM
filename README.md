# Установите зависимости: 

pip install -r requirements.txt

# Запуск сервера:

uvicorn main:app --reload

Swagger UI по адресу: http://127.0.0.1:8000/docs

# Модель данных:

- `Lead`** — лид. Уникальный идентификатор: `external_id` (например, телефон или email)
- `Operator`** — оператор. Поля: `name`, `is_active`, `load_limit` (максимальное количество обращений)
- `Source`** — источник обращения (например, Telegram, WhatsApp)
- `SourceOperatorConfig`** — связь источника и оператора с весом (`weight`). Определяет приоритет распределения
- `Contact`** — обращение лида. Связывает `Lead`, `Source` и `Operator`


# Примеры запросов:

bash curl -X POST "http://127.0.0.1:8000/contacts/" \
-H "Content-Type: application/json" \
-d '{ "lead_external_id": "client123", "source_name": "Telegram", "details": "Интересует услуга X" }' 

## Ответ:

json \
{ \
  "id": 1, \
  "lead_id": 1, \
  "source_id": 1, \
  "operator_id": 2, \
  "details": "Интересует услуга X" \
} 

## Поле operator_id назначается автоматически на основе:

активности оператора (is_active) \
лимита нагрузки (load_limit) \
веса в SourceOperatorConfig 

## Получение информации о лиде:

curl -X GET "http://127.0.0.1:8000/leads/client123" 

## Ответ:

{ \
  "external_id": "client123", \
  "created_at": "2025-04-05T10:00:00", \
  "contacts": [ \
    { \
      "id": 1, \
      "source_name": "Telegram", \
      "operator_name": "Иван", \
      "details": "Интересует услуга X", \
      "created_at": "2025-04-05T10:05:00" \
    } \
  ] \
} 

## Просмотр всех операторов:

curl -X GET "http://127.0.0.1:8000/operators/" 

## Ответ:

[ \
  { \
    "id": 1, \
    "name": "Иван", \
    "is_active": true, \
    "load_limit": 10 \
  }, \
  { \
    "id": 2, \
    "name": "Ольга", \
    "is_active": true, \
    "load_limit": 8 \
  } \
] 

## Обновление активности оператора:

curl -X PATCH "http://127.0.0.1:8000/operators/2" \
     -H "Content-Type: application/json" \
     -d '{ \
       "is_active": false \
     }' 

## "Оператор больше не будет получать новые обращения"


# Технологии:

Python 3.12.7 \
FastAPI \
SQLAlchemy (sync) \
SQLite \
Pydantic
