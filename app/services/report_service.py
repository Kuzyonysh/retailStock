
from decimal import Decimal

from app.reports.dto import StockDTO, ProfitDTO


class ReportService:

    def __init__(self, saleRepo, productRepo):
        self.saleRepo = saleRepo
        self.productRepo = productRepo

    # Формирование отчёта о продажах
    def generateDailyReport(self, start, end):
        sales = self.saleRepo.getSalesByPeriod(start, end)

        soldProducts = {}

        for sale in sales:
            for item in sale.items:
                productName = item.product.name

                soldProducts[productName] = (
                    soldProducts.get(productName, 0) + item.quantity
                )

        sold = [
            {
                "name": name,
                "qty": quantity
            }
            for name, quantity in sorted(
                soldProducts.items(),
                key=lambda item: item[1],
                reverse=True
            )
        ]

        productsToOrder = self.getReorderList()

        return {
            "period": (
                f"{start.strftime('%d.%m.%Y')} — "
                f"{end.strftime('%d.%m.%Y')}"
            ),
            "sold": sold,
            "to_order": productsToOrder
        }

    # Получение списка товаров с недостаточным остатком
    def getReorderList(self):
        products = self.productRepo.findBelowMin()

        return [
            {
                "id": product.id,
                "article": product.article,
                "name": product.name,
                "quantity": product.quantity,
                "minStock": product.min_stock,
                "recommendedQuantity": (
                    product.min_stock - product.quantity
                )
            }
            for product in products
        ]

    # Формирование отчёта об остатках
    def getStockReport(self):
        products = self.productRepo.findAll()

        return [
            StockDTO(
                article=product.article,
                name=product.name,
                quantity=product.quantity,
                minStock=product.min_stock
            )
            for product in products
        ]

    # Расчёт выручки за период
    def calculateProfit(self, start, end):
        sales = self.saleRepo.getSalesByPeriod(start, end)

        revenue = sum(
            (sale.total for sale in sales),
            start=Decimal("0")
        )

        return ProfitDTO(profit=revenue)
