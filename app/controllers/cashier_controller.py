from app.controllers.interfaces.cashier_controller import ICashierController


class CashierController(ICashierController):

    def __init__(self, stockService, saleService):
        self.stockService = stockService
        self.saleService = saleService

    def searchProduct(self, query):
        return self.stockService.findProduct(query)

    def processSale(self, sellerId, items):
        return self.saleService.processSale(sellerId, items)

    def getProduct(self, productId):
        return self.stockService.getProduct(productId)