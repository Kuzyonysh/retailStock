
from fastapi import HTTPException

from app.models.product import Product
from app.models.stock_movement import Supply, WriteOff
from app.models.notification import Notification
from app.models.supplier_order import SupplierOrder, ORDER_CREATED


class StockService:
    def __init__(self, productRepo, supplyRepo, notificationRepo, orderRepo, db):
        self.productRepo = productRepo
        self.supplyRepo = supplyRepo
        self.notificationRepo = notificationRepo
        self.orderRepo = orderRepo
        self.db = db

    # Получение всех товаров
    def getProducts(self):
        return self.productRepo.findAll()

    # Поиск товаров
    def findProduct(self, query):
        products = self.productRepo.findAll()
        query = query.lower().strip()

        return [
            product for product in products
            if query in product.name.lower()
            or query in product.article.lower()
        ]

    # Получение товара по ID
    def getProduct(self, productId):
        product = self.productRepo.findById(productId)

        if not product:
            raise HTTPException(
                status_code=404,
                detail="Товар не найден"
            )

        return product

    # Регистрация поставки
    def acceptSupply(self, productId, qty, orderId=None):
        product = self.getProduct(productId)
        order = self.getOpenOrder(orderId, productId) if orderId else None

        try:
            supply = Supply(
                product=product,
                quantity=qty
            )

            supply.accept()
            self.supplyRepo.save(supply)

            if order:
                order.markReceived()

            if not product.isBelowMin():
                notifications = self.notificationRepo.findUnreadByProduct(
                    productId
                )

                for notification in notifications:
                    notification.is_read = True

            self.db.commit()

            return supply

        except ValueError as error:
            self.db.rollback()
            raise HTTPException(
                status_code=400,
                detail=str(error)
            )

        except Exception:
            self.db.rollback()
            raise

    # Получение незакрытого заказа поставщику
    def getOpenOrder(self, orderId, productId):
        order = self.orderRepo.findById(orderId)

        if not order:
            raise HTTPException(
                status_code=404,
                detail="Заказ не найден"
            )

        if order.product_id != productId or order.status != ORDER_CREATED:
            raise HTTPException(
                status_code=400,
                detail="Заказ не относится к этому товару или уже закрыт"
            )

        return order

    # Создание заказа поставщику
    def createOrder(self, productId, qty, total, adminId):
        product = self.getProduct(productId)

        if total is None:
            total = product.price * qty

        try:
            order = SupplierOrder(
                product=product,
                quantity=qty,
                total=total,
                admin_id=adminId
            )

            self.orderRepo.save(order)
            self.db.commit()

            return order

        except Exception:
            self.db.rollback()
            raise

    # Список заказов поставщику
    def getOrders(self, productId=None, onlyOpen=False):
        if productId is not None and onlyOpen:
            return self.orderRepo.findOpenByProduct(productId)

        orders = self.orderRepo.findAll()

        if productId is not None:
            orders = [o for o in orders if o.product_id == productId]

        if onlyOpen:
            orders = [o for o in orders if o.status == ORDER_CREATED]

        return orders

    # Списание товара
    def writeOff(self, productId, qty, reason):
        product = self.getProduct(productId)

        try:
            writeOff = WriteOff(
                product=product,
                quantity=qty,
                reason=reason
            )

            writeOff.apply()
            self.supplyRepo.save(writeOff)

            self.checkLow(product)

            self.db.commit()

            return writeOff

        except ValueError as error:
            self.db.rollback()
            raise HTTPException(
                status_code=400,
                detail=str(error)
            )

        except Exception:
            self.db.rollback()
            raise

    # Проверка минимального остатка
    def checkLow(self, product):
        if not product.isBelowMin():
            return

        notifications = self.notificationRepo.findUnreadByProduct(
            product.id
        )

        if notifications:
            return

        notification = Notification(
            product=product,
            message=(
                f"Заканчивается товар: {product.name}. "
                f"Остаток: {product.quantity}"
            )
        )

        self.notificationRepo.save(notification)

    # Добавление товара
    def addProduct(self, productDTO):
        try:
            product = Product(
                article=productDTO.article,
                name=productDTO.name,
                price=productDTO.price,
                quantity=productDTO.quantity,
                min_stock=productDTO.min_stock
            )

            self.productRepo.save(product)

            self.db.commit()

            return product

        except Exception:
            self.db.rollback()
            raise

    # Изменение товара
    def editProduct(self, productId, productDTO):
        product = self.getProduct(productId)

        try:
            product.article = productDTO.article
            product.name = productDTO.name
            product.price = productDTO.price
            product.min_stock = productDTO.min_stock

            self.db.commit()

            return product

        except Exception:
            self.db.rollback()
            raise
