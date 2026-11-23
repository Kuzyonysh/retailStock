# RetailStock
Запуск:  pip install -r requirements.txt  &&  uvicorn main:app --reload
Сайт: http://127.0.0.1:8000   API-документация: /docs   Тесты: pytest
Логины (пароли): admin / admin123 — администратор, cashier / cashier123 — кассир, owner / owner123 — владелец.
PostgreSQL: задайте DATABASE_URL=postgresql+psycopg2://user:pass@localhost/retailstock
