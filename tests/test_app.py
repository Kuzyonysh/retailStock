
import pytest
import hashlib

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from main import app
from app.database import Base, get_db
from app.models import (
    User,
    Administrator,
    Cashier,
    Owner,
    Product
)


# ==========================================
# Настройка тестовой базы данных
# ==========================================

TEST_DATABASE_URL = (
    "postgresql+psycopg://postgres:postgres"
    "@localhost:5433/retailstock_test"
)

testEngine = create_engine(
    TEST_DATABASE_URL,
    pool_pre_ping=True
)

TestingSessionLocal = sessionmaker(
    bind=testEngine,
    autocommit=False,
    autoflush=False
)


def hashPassword(password):
    return hashlib.sha256(
        ("rs$" + password).encode()
    ).hexdigest()


@pytest.fixture(scope="session", autouse=True)
def prepareDatabase():
    Base.metadata.create_all(bind=testEngine)

    # Создаём тестовых пользователей.
    with TestingSessionLocal() as db:
        users = [
            Administrator(
                login="admin",
                password_hash=hashPassword("admin123")
            ),
            Cashier(
                login="cashier",
                password_hash=hashPassword("cashier123")
            ),
            Owner(
                login="owner",
                password_hash=hashPassword("owner123")
            )
        ]

        for user in users:
            existingUser = db.query(User).filter_by(
                login=user.login
            ).first()

            if not existingUser:
                db.add(user)

        db.commit()

    yield

    testEngine.dispose()


@pytest.fixture
def dbSession():
    connection = testEngine.connect()
    transaction = connection.begin()

    db = TestingSessionLocal(bind=connection)

    yield db

    db.close()
    transaction.rollback()
    connection.close()


@pytest.fixture
def client(dbSession):
    def overrideGetDb():
        yield dbSession

    app.dependency_overrides[get_db] = overrideGetDb

    with TestClient(app) as testClient:
        yield testClient

    app.dependency_overrides.clear()


# ==========================================
# Вспомогательные функции
# ==========================================

def login(client, username, password):
    response = client.post(
        "/api/login",
        json={
            "login": username,
            "password": password
        }
    )

    return response


def getHeaders(client, username, password):
    response = login(client, username, password)

    assert response.status_code == 200

    token = response.json()["token"]

    return {"X-Token": token}


def createTestProduct(
    dbSession,
    article,
    name,
    price,
    quantity,
    minStock
):
    product = Product(
        article=article,
        name=name,
        price=price,
        quantity=quantity,
        min_stock=minStock
    )

    dbSession.add(product)
    dbSession.flush()

    return product


# ==========================================
# 1. Авторизация и роли
# ==========================================

def test_admin_login(client):
    response = login(client, "admin", "admin123")

    assert response.status_code == 200
    assert response.json()["role"] == "admin"
    assert response.json()["token"]


def test_cashier_login(client):
    response = login(client, "cashier", "cashier123")

    assert response.status_code == 200
    assert response.json()["role"] == "cashier"


def test_owner_login(client):
    response = login(client, "owner", "owner123")

    assert response.status_code == 200
    assert response.json()["role"] == "owner"


def test_login_wrong_password(client):
    response = login(client, "admin", "wrong_password")

    assert response.status_code == 401


def test_login_unknown_user(client):
    response = login(client, "unknown", "password")

    assert response.status_code == 401


def test_products_require_authentication(client):
    response = client.get("/api/products")

    assert response.status_code == 401


# ==========================================
# 2. Продажи
# ==========================================


def test_sale_invalid_quantity(client, dbSession):
    headers = getHeaders(
        client,
        "cashier",
        "cashier123"
    )

    product = createTestProduct(
        dbSession,
        "SALE002",
        "Тестовый товар",
        5.00,
        10,
        2
    )

    dbSession.commit()

    response = client.post(
        "/api/sales",
        json={
            "items": [
                {
                    "product_id": product.id,
                    "quantity": 0
                }
            ]
        },
        headers=headers
    )

    assert response.status_code == 422


# ==========================================
# 3. Уведомления и поставки
# ==========================================

def test_low_stock_notification_and_supply(client, dbSession):
    adminHeaders = getHeaders(
        client,
        "admin",
        "admin123"
    )

    product = createTestProduct(
        dbSession,
        "SUGAR001",
        "Тестовый сахар",
        4.00,
        10,
        5
    )

    productId = product.id

    dbSession.commit()

    response = client.post(
        "/api/writeoff",
        json={
            "product_id": productId,
            "quantity": 7,
            "reason": "Проверка низкого остатка"
        },
        headers=adminHeaders
    )

    assert response.status_code == 200

    dbSession.expire_all()

    product = dbSession.get(Product, productId)

    assert product.quantity == 3
    assert product.isBelowMin()

    response = client.get(
        "/api/notifications",
        headers=adminHeaders
    )

    assert response.status_code == 200

    notifications = response.json()

    assert any(
        item["product_id"] == productId
        for item in notifications
    )

    response = client.post(
        "/api/supply",
        json={
            "product_id": productId,
            "quantity": 20
        },
        headers=adminHeaders
    )

    assert response.status_code == 200
    assert response.json()["quantity"] == 20

    dbSession.expire_all()

    product = dbSession.get(Product, productId)

    assert product.quantity == 23
    assert not product.isBelowMin()


def test_supply_invalid_quantity(client, dbSession):
    adminHeaders = getHeaders(
        client,
        "admin",
        "admin123"
    )

    product = createTestProduct(
        dbSession,
        "SUGAR002",
        "Сахар для проверки",
        4.00,
        10,
        5
    )

    dbSession.commit()

    response = client.post(
        "/api/supply",
        json={
            "product_id": product.id,
            "quantity": 0
        },
        headers=adminHeaders
    )

    assert response.status_code == 422



# ==========================================
# 4. Проверка доступа по ролям
# ==========================================

def test_cashier_cannot_use_admin_api(client):
    cashierHeaders = getHeaders(
        client,
        "cashier",
        "cashier123"
    )

    response = client.get(
        "/api/reports",
        headers=cashierHeaders
    )

    assert response.status_code == 403


def test_cashier_cannot_add_product(client):
    cashierHeaders = getHeaders(
        client,
        "cashier",
        "cashier123"
    )

    response = client.post(
        "/api/products",
        json={
            "article": "FORBIDDEN001",
            "name": "Запрещённый товар",
            "price": 5.00,
            "quantity": 10,
            "min_stock": 2
        },
        headers=cashierHeaders
    )

    assert response.status_code == 403


def test_owner_cannot_use_admin_reports(client):
    ownerHeaders = getHeaders(
        client,
        "owner",
        "owner123"
    )

    response = client.get(
        "/api/reports",
        headers=ownerHeaders
    )

    assert response.status_code == 403


def test_cashier_cannot_view_notifications(client):
    cashierHeaders = getHeaders(
        client,
        "cashier",
        "cashier123"
    )

    response = client.get(
        "/api/notifications",
        headers=cashierHeaders
    )

    assert response.status_code == 403


# ==========================================
# 5. Управление товарами
# ==========================================

def test_admin_can_add_product(client, dbSession):
    adminHeaders = getHeaders(
        client,
        "admin",
        "admin123"
    )

    response = client.post(
        "/api/products",
        json={
            "article": "ADD001",
            "name": "Новый товар",
            "price": 6.50,
            "quantity": 15,
            "min_stock": 5
        },
        headers=adminHeaders
    )

    assert response.status_code == 200

    product = dbSession.query(Product).filter_by(
        article="ADD001"
    ).first()

    assert product is not None
    assert product.quantity == 15


def test_admin_can_edit_product(client, dbSession):
    adminHeaders = getHeaders(
        client,
        "admin",
        "admin123"
    )

    product = createTestProduct(
        dbSession,
        "EDIT001",
        "Старое название",
        3.00,
        10,
        2
    )

    productId = product.id
    dbSession.commit()

    response = client.put(
        f"/api/products/{productId}",
        json={
            "article": "EDIT001",
            "name": "Новое название",
            "price": 4.50,
            "min_stock": 5
        },
        headers=adminHeaders
    )

    assert response.status_code == 200
    assert response.json()["name"] == "Новое название"

    dbSession.expire_all()

    product = dbSession.get(Product, productId)

    assert product.name == "Новое название"


def test_product_search(client, dbSession):
    cashierHeaders = getHeaders(
        client,
        "cashier",
        "cashier123"
    )

    createTestProduct(
        dbSession,
        "SEARCH001",
        "Тестовый чай",
        3.50,
        10,
        2
    )

    dbSession.commit()

    response = client.get(
        "/api/products",
        params={"q": "Тестовый чай"},
        headers=cashierHeaders
    )

    assert response.status_code == 200

    assert any(
        item["article"] == "SEARCH001"
        for item in response.json()
    )


# ==========================================
# 6. Отчёты
# ==========================================

def test_admin_can_generate_report(client):
    adminHeaders = getHeaders(
        client,
        "admin",
        "admin123"
    )

    response = client.get(
        "/api/reports",
        headers=adminHeaders
    )

    assert response.status_code == 200

    data = response.json()

    assert "sold" in data
    assert "to_order" in data
    assert "period" in data


def test_admin_can_get_reorder_list(client):
    adminHeaders = getHeaders(
        client,
        "admin",
        "admin123"
    )

    response = client.get(
        "/api/reports/reorder",
        headers=adminHeaders
    )

    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_cashier_cannot_get_reorder_list(client):
    cashierHeaders = getHeaders(
        client,
        "cashier",
        "cashier123"
    )

    response = client.get(
        "/api/reports/reorder",
        headers=cashierHeaders
    )

    assert response.status_code == 403


# ==========================================
# 7. Проверка PostgreSQL
# ==========================================

def test_database_connection(dbSession):
    from sqlalchemy import text

    result = dbSession.execute(
        text("SELECT 1")
    ).scalar()

    assert result == 1


def test_product_persisted_in_database(dbSession):
    product = createTestProduct(
        dbSession,
        "PERSIST001",
        "Проверка сохранения",
        8.00,
        12,
        3
    )

    productId = product.id
    dbSession.commit()

    dbSession.expire_all()

    savedProduct = dbSession.get(Product, productId)

    assert savedProduct is not None
    assert savedProduct.article == "PERSIST001"
    assert savedProduct.quantity == 12


# ==========================================
# 8. Проверка доступности API
# ==========================================

def test_health_endpoint(client):
    response = client.get("/api/health")

    assert response.status_code == 200
    assert response.json()["ok"] is True
