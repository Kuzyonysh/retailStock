from abc import abstractmethod

from app.repositories.interfaces.base_repository import IRepository


class INotificationRepository(IRepository):

    @abstractmethod
    def findUnreadByProduct(self, productId):
        pass