from abc import ABC, abstractmethod
from typing import TypeVar, Generic


T = TypeVar("T")


class IRepository(ABC, Generic[T]):

    @abstractmethod
    def save(self, entity):
        pass

    @abstractmethod
    def findById(self, id):
        pass

    @abstractmethod
    def findAll(self):
        pass
