from abc import abstractmethod

from app.repositories.interfaces.base_repository import IRepository


class IUserRepository(IRepository):

    @abstractmethod
    def findByLogin(self, login):
        pass