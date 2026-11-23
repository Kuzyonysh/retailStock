from datetime import datetime

from sqlalchemy import Column, Integer, String, DateTime, Numeric, ForeignKey
from sqlalchemy.orm import relationship

from app.database import Base


ORDER_CREATED = "Создан"
ORDER_RECEIVED = "Получен"


class SupplierOrder(Base):
    """Заказ на пополнение (заявка поставщику)."""
    __tablename__ = "supplier_orders"

    id = Column(Integer, primary_key=True)
    created_at = Column(DateTime, default=datetime.now)
    status = Column(String(50), default=ORDER_CREATED, nullable=False)
    total = Column(Numeric(10, 2), default=0)
    quantity = Column(Integer, nullable=False)

    product_id = Column(Integer, ForeignKey("products.id"), nullable=False)
    admin_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    product = relationship("Product")
    admin = relationship("User")

    def markReceived(self):
        self.status = ORDER_RECEIVED
