from abc import abstractmethod

from app.repositories.interfaces.base_repository import IRepository


class IProductRepository(IRepository):

    @abstractmethod
    def findByArticle(self, article):
        pass

    @abstractmethod
    def findBelowMin(self):
        pass