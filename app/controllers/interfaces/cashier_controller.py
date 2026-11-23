from abc import ABC, abstractmethod


class ICashierController(ABC):

    @abstractmethod
    def searchProduct(self, query):
        pass

    @abstractmethod
    def processSale(self, sellerId, productId, qty):
        pass

    @abstractmethod
    def getProduct(self, productId):
        pass