from abc import ABC, abstractmethod


class IAdminController(ABC):

    @abstractmethod
    def addProduct(self, productDTO):
        pass

    @abstractmethod
    def editProduct(self, productId, productDTO):
        pass

    @abstractmethod
    def registerSupply(self, productId, qty, orderId=None):
        pass

    @abstractmethod
    def createOrder(self, productId, qty, total, adminId):
        pass

    @abstractmethod
    def getOrders(self, productId=None, onlyOpen=False):
        pass

    @abstractmethod
    def writeOff(self, productId, qty, reason):
        pass