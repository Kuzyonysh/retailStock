from abc import abstractmethod

from app.repositories.interfaces.base_repository import IRepository


class ISaleRepository(IRepository):

    @abstractmethod
    def getSalesByPeriod(self, start, end):
        pass