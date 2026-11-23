
from fastapi import HTTPException

from app.models.sale import Sale
from app.models.notification import Notification


class SaleService:
    def __init__(self, productRepo, saleRepo, notificationRepo, db):
        self.productRepo = productRepo
        self.saleRepo = saleRepo
        self.notificationRepo = notificationRepo
        self.db = db

    # Оформление продажи
    def processSale(self, sellerId, items):
        if not items:
            raise HTTPException(
                status_code=400,
                detail="Продажа не содержит товаров"
            )

        try:
            sale = Sale(seller_id=sellerId)
            products = {}

            for item in items:
                product = self.productRepo.findById(item.product_id)

                if not product:
                    raise HTTPException(
                        status_code=404,
                        detail=f"Товар с ID {item.product_id} не найден"
                    )

                sale.addItem(product, item.quantity)
                products[product.id] = product

            # Уменьшаем остатки и рассчитываем сумму
            sale.complete()

            # Проверяем остатки после продажи
            for product in products.values():
                self.checkLow(product)

            self.saleRepo.save(sale)
            self.db.commit()

            return sale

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

    # Получение всех продаж
    def getSales(self):
        return self.saleRepo.findAll()

    # Получение продаж за период
    def getSalesByPeriod(self, start, end):
        return self.saleRepo.getSalesByPeriod(start, end)
