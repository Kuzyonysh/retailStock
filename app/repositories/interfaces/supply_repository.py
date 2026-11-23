from abc import abstractmethod

from app.repositories.interfaces.base_repository import IRepository


class ISupplyRepository(IRepository):

    @abstractmethod
    def findByProduct(self, productId):
        pass