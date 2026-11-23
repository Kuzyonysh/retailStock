
from datetime import datetime, timedelta

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.database import get_db
from app import schemas as s

from app.dependencies import (
    getAuthController,
    getCashierController,
    getAdminController,
    getReportController,
    getCurrentUser,
    getAdmin
)

from app.factories.repository_factory import RepositoryFactory


router = APIRouter(prefix="/api")


# Формирование ответа с информацией о товаре
def productResponse(product):
    return {
        "id": product.id,
        "article": product.article,
        "name": product.name,
        "price": product.price,
        "quantity": product.quantity,
        "min_stock": product.min_stock,
        "below_min": product.isBelowMin(),
        "unit": "шт"
    }


# Авторизация
@router.post("/login")
def login(
    data: s.LoginSchema,
    controller=Depends(getAuthController)
):
    return controller.login(data.login, data.password)


# Получение и поиск товаров
@router.get(
    "/products",
    response_model=list[s.ProductResponseSchema]
)
def products(
    q: str = "",
    user=Depends(getCurrentUser),
    controller=Depends(getCashierController)
):
    products = controller.searchProduct(q)

    return [
        productResponse(product)
        for product in products
    ]


# Получение одного товара
@router.get(
    "/products/{productId}",
    response_model=s.ProductResponseSchema
)
def getProduct(
    productId: int,
    user=Depends(getCurrentUser),
    controller=Depends(getCashierController)
):
    product = controller.getProduct(productId)

    return productResponse(product)


# Добавление товара
@router.post("/products")
def addProduct(
    data: s.ProductCreateSchema,
    user=Depends(getAdmin),
    controller=Depends(getAdminController)
):
    product = controller.addProduct(data)

    return productResponse(product)


# Изменение товара
@router.put("/products/{productId}")
def editProduct(
    productId: int,
    data: s.ProductUpdateSchema,
    user=Depends(getAdmin),
    controller=Depends(getAdminController)
):
    product = controller.editProduct(productId, data)

    return productResponse(product)


# Регистрация поставки
@router.post("/supply")
def acceptSupply(
    data: s.SupplySchema,
    user=Depends(getAdmin),
    controller=Depends(getAdminController)
):
    supply = controller.registerSupply(
        data.product_id,
        data.quantity,
        data.order_id
    )

    return {
        "id": supply.id,
        "product_id": supply.product_id,
        "quantity": supply.quantity
    }


# Формирование ответа с информацией о заказе поставщику
def orderResponse(order):
    return {
        "id": order.id,
        "product_id": order.product_id,
        "product": order.product.name,
        "unit": "шт",
        "quantity": order.quantity,
        "total": order.total,
        "status": order.status,
        "created_at": order.created_at,
        "admin_id": order.admin_id
    }


# Создание заказа поставщику
@router.post("/orders")
def createOrder(
    data: s.SupplierOrderCreateSchema,
    user=Depends(getAdmin),
    controller=Depends(getAdminController)
):
    order = controller.createOrder(
        data.product_id,
        data.quantity,
        data.total,
        user.id
    )

    return orderResponse(order)


# Список заказов поставщику
@router.get("/orders")
def getOrders(
    product_id: int = None,
    only_open: bool = False,
    user=Depends(getAdmin),
    controller=Depends(getAdminController)
):
    return [
        orderResponse(order)
        for order in controller.getOrders(product_id, only_open)
    ]


# Списание товара
@router.post("/writeoff")
def writeOff(
    data: s.WriteOffSchema,
    user=Depends(getAdmin),
    controller=Depends(getAdminController)
):
    writeOff = controller.writeOff(
        data.product_id,
        data.quantity,
        data.reason
    )

    return {
        "id": writeOff.id,
        "product_id": writeOff.product_id,
        "quantity": writeOff.quantity,
        "reason": writeOff.reason
    }


# Оформление продажи
@router.post("/sales")
def processSale(
    data: s.SaleSchema,
    user=Depends(getCurrentUser),
    controller=Depends(getCashierController)
):
    if not data.items:
        raise HTTPException(
            status_code=400,
            detail="Продажа не содержит товаров"
        )

    sale = controller.processSale(
        user.id,
        data.items
    )

    firstItem = sale.items[0]

    return {
        "sale_id": sale.id,
        "total": sale.total,
        "product": firstItem.product.name,
        "unit": "шт",
        "new_quantity": firstItem.product.quantity
    }


# Ежедневный отчёт
@router.get("/reports")
def generateReport(
    start: datetime = None,
    end: datetime = None,
    user=Depends(getAdmin),
    controller=Depends(getReportController)
):
    end = end or datetime.now()
    start = start or end - timedelta(days=7)

    return controller.generateDailyReport(start, end)


# Список товаров, которые нужно заказать
@router.get("/reports/reorder")
def getReorderList(
    user=Depends(getAdmin),
    controller=Depends(getReportController)
):
    return controller.getReorderList()


# Получение уведомлений
@router.get("/notifications")
def getNotifications(
    user=Depends(getAdmin),
    db: Session = Depends(get_db)
):
    factory = RepositoryFactory(db)

    notificationRepo = factory.createNotificationRepository()
    notifications = notificationRepo.findAll()

    return [
        {
            "id": notification.id,
            "product_id": notification.product_id,
            "message": notification.message
        }
        for notification in notifications
        if not notification.is_read
    ]


# Проверка подключения к БД
@router.get("/health")
def health(db: Session = Depends(get_db)):
    db.execute(text("SELECT 1"))

    return {
        "ok": True
    }
