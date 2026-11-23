from datetime import datetime

from sqlalchemy import Column, Integer, DateTime, Numeric, ForeignKey
from sqlalchemy.orm import relationship

from app.database import Base

class Sale(Base):
    __tablename__ = "sales"

    id = Column(Integer, primary_key=True)
    date = Column(DateTime, default=datetime.now)
    total = Column(Numeric(10, 2), default=0)

    seller_id = Column(Integer, ForeignKey("users.id"))

    seller = relationship("User", back_populates="sales")

    items = relationship(
        "SaleItem",
        back_populates="sale",
        cascade="all, delete-orphan"
    )

    def addItem(self,p,qty):
        if qty <= 0:
            raise ValueError("Количество должно быть положительным")

        item = SaleItem(
            product=p,
            quantity=qty,
            price=p.price
        )
        self.items.append(item)

    def complete(self) -> None:
        for item in self.items:
            item.product.decrease(item.quantity)

        self.total = sum(
            (item.subtotal() for item in self.items),
            start=0
        )

class SaleItem(Base):
    __tablename__ = "sale_items"

    id = Column(Integer, primary_key=True)

    sale_id = Column(Integer, ForeignKey("sales.id"))
    product_id = Column(Integer, ForeignKey("products.id"))

    quantity = Column(Integer)
    price = Column(Numeric(10, 2))

    sale = relationship("Sale", back_populates="items")
    product = relationship("Product", back_populates="sale_items")

    def subtotal(self):
        return self.quantity * self.price