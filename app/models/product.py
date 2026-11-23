from sqlalchemy import Column, Integer, String, Numeric
from sqlalchemy.orm import relationship

from app.database import Base

class Product(Base):
    __tablename__ = "products"

    id = Column(Integer, primary_key=True)
    article = Column(String(100),nullable=False)
    name = Column(String(100),nullable=False)
    price = Column(Numeric,nullable=False)
    quantity = Column(Integer,default=0)
    min_stock = Column(Integer,default=0)

    sale_items = relationship("SaleItem", back_populates="product")
    stock_movements = relationship("StockMovement", back_populates="product")
    notifications = relationship("Notification", back_populates="product")

    def isBelowMin(self):
        return self.quantity < self.min_stock

    def decrease(self,qty):
        if qty <=0 :
            raise ValueError("Количество должно быть положительным")
        if qty>self.quantity:
            raise ValueError("Недостаточно товара на складе")

        self.quantity -= qty

    def increase(self,qty):
        if qty <=0 :
            raise ValueError("Количество должно быть положительным")
        self.quantity += qty
    