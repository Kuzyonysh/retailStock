from app.models.supplier_order import SupplierOrder, ORDER_CREATED
from app.repositories.interfaces.supplier_order_repository import ISupplierOrderRepository


class SupplierOrderRepository(ISupplierOrderRepository):

    def __init__(self, db):
        self.db = db

    def save(self, entity):
        self.db.add(entity)

    def findById(self, id):
        return self.db.get(SupplierOrder, id)

    def findAll(self):
        return self.db.query(SupplierOrder).order_by(
            SupplierOrder.id.desc()
        ).all()

    def findOpenByProduct(self, productId):
        return self.db.query(SupplierOrder).filter_by(
            product_id=productId,
            status=ORDER_CREATED
        ).order_by(SupplierOrder.id.desc()).all()
