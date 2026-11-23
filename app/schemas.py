
from decimal import Decimal

from pydantic import BaseModel, Field, ConfigDict


# Авторизация
class LoginSchema(BaseModel):
    login: str
    password: str


# Создание товара
class ProductCreateSchema(BaseModel):
    article: str = Field(min_length=1)
    name: str = Field(min_length=1)
    price: Decimal = Field(gt=0)
    quantity: int = Field(ge=0)
    min_stock: int = Field(ge=0)


# Изменение товара
class ProductUpdateSchema(BaseModel):
    article: str = Field(min_length=1)
    name: str = Field(min_length=1)
    price: Decimal = Field(gt=0)
    min_stock: int = Field(ge=0)


# Поставка
class SupplySchema(BaseModel):
    product_id: int
    quantity: int = Field(gt=0)
    order_id: int | None = None


# Заказ поставщику
class SupplierOrderCreateSchema(BaseModel):
    product_id: int
    quantity: int = Field(gt=0)
    total: Decimal | None = Field(default=None, ge=0)


# Списание
class WriteOffSchema(BaseModel):
    product_id: int
    quantity: int = Field(gt=0)
    reason: str = Field(min_length=1)


# Позиция продажи
class SaleItemSchema(BaseModel):
    product_id: int
    quantity: int = Field(gt=0)


# Продажа
class SaleSchema(BaseModel):
    items: list[SaleItemSchema]


# Ответ с информацией о товаре
class ProductResponseSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    article: str
    name: str
    price: Decimal
    quantity: int
    min_stock: int
    below_min: bool
    unit: str = "шт"
