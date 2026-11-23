from abc import abstractmethod

from app.repositories.interfaces.base_repository import IRepository


class ISupplierOrderRepository(IRepository):

    @abstractmethod
    def findOpenByProduct(self, productId):
        pass
