
from datetime import datetime

from sqlalchemy import Column, Integer, String, DateTime, Boolean, ForeignKey
from sqlalchemy.orm import relationship

from app.database import Base


class Notification(Base):
    __tablename__ = "notifications"

    id = Column(Integer, primary_key=True)
    message = Column(String)
    created_at = Column(DateTime, default=datetime.now)
    is_read = Column(Boolean, default=False)

    product_id = Column(Integer, ForeignKey("products.id"))

    product = relationship("Product", back_populates="notifications")
