from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import relationship
from abc import ABC, abstractmethod

from app.database import Base

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True)
    login = Column(String(100),nullable=False)
    password_hash= Column(String(100),nullable=False)
    role = Column(String(100),nullable=False)

    sales= relationship("Sale", back_populates="seller")

    """ Обозначаем, что класс абстрактный. Полиморфизм по role """
    __mapper_args__ = {
        "polymorphic_on": role,
        "polymorphic_abstract": True
    }

    @abstractmethod
    def authenticate(self, login, password):
        pass

class Cashier(User):
    __mapper_args__ = {
        "polymorphic_identity": "cashier",
    }

    def findProduct(self,query):
        pass

    def sellProduct(self,query):
        pass


class Administrator(User):
    __mapper_args__ = {
        "polymorphic_identity": "admin"
    }

    def addProduct(self, product):
        pass

    def editProduct(self, product):
        pass

    def registerSupply(self, product, qty: int):
        pass

    def viewReports(self):
        pass


class Owner(User):
    __mapper_args__ = {
        "polymorphic_identity": "owner"
    }

    def viewStock(self):
        pass

    def viewProfit(self):
        pass