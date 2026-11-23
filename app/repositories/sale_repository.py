from app.models.sale import Sale
from app.repositories.interfaces.sale_repository import ISaleRepository


class SaleRepository(ISaleRepository):

    def __init__(self, db):
        self.db = db

    def save(self, entity):
        self.db.add(entity)

    def findById(self, id):
        return self.db.get(Sale, id)

    def findAll(self):
        return self.db.query(Sale).all()

    def getSalesByPeriod(self, start, end):
        return self.db.query(Sale).filter(
            Sale.date >= start,
            Sale.date <= end
        ).all()
