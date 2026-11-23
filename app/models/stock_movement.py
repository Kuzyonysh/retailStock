
from datetime import datetime

from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.orm import relationship

from app.database import Base


class StockMovement(Base):
    __tablename__ = "stock_movements"

    id = Column(Integer, primary_key=True)
    date = Column(DateTime, default=datetime.now)
    quantity = Column(Integer)

    product_id = Column(Integer, ForeignKey("products.id"))
    movement_type = Column(String)

    reason = Column(String)

    product = relationship("Product", back_populates="stock_movements")

    __mapper_args__ = {
        "polymorphic_on": movement_type,
        "polymorphic_abstract": True
    }

    def apply(self):
        raise NotImplementedError


class Supply(StockMovement):
    __mapper_args__ = {
        "polymorphic_identity": "supply"
    }

    def accept(self):
        self.product.increase(self.quantity)

    def apply(self):
        self.accept()


class WriteOff(StockMovement):
    __mapper_args__ = {
        "polymorphic_identity": "write_off"
    }

    def apply(self):
        self.product.decrease(self.quantity)
