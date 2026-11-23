from app.controllers.interfaces.admin_controller import IAdminController


class AdminController(IAdminController):

    def __init__(self, stockService):
        self.stockService = stockService

    def addProduct(self, productDTO):
        return self.stockService.addProduct(productDTO)

    def editProduct(self, productId, productDTO):
        return self.stockService.editProduct(
            productId,
            productDTO
        )

    def registerSupply(self, productId, qty, orderId=None):
        return self.stockService.acceptSupply(
            productId,
            qty,
            orderId
        )

    def createOrder(self, productId, qty, total, adminId):
        return self.stockService.createOrder(
            productId,
            qty,
            total,
            adminId
        )

    def getOrders(self, productId=None, onlyOpen=False):
        return self.stockService.getOrders(productId, onlyOpen)

    def writeOff(self, productId, qty, reason):
        return self.stockService.writeOff(
            productId,
            qty,
            reason
        )