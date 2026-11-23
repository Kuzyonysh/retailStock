from abc import ABC, abstractmethod


class IAuthController(ABC):

    @abstractmethod
    def login(self, login, password):
        pass

    @abstractmethod
    def getUser(self, token):
        pass
