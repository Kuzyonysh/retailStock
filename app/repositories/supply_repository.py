from app.models.stock_movement import StockMovement
from app.repositories.interfaces.supply_repository import ISupplyRepository


class SupplyRepository(ISupplyRepository):

    def __init__(self, db):
        self.db = db

    def save(self, entity):
        self.db.add(entity)

    def findById(self, id):
        return self.db.get(StockMovement, id)

    def findAll(self):
        return self.db.query(StockMovement).all()

    def findByProduct(self, productId):
        return self.db.query(StockMovement).filter_by(
            product_id=productId
        ).all()
