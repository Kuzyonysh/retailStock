from app.models.product import Product
from app.repositories.interfaces.product_repository import IProductRepository


class ProductRepository(IProductRepository):

    def __init__(self, db):
        self.db = db

    def save(self, entity):
        self.db.add(entity)

    def findById(self, id):
        return self.db.get(Product, id)

    def findAll(self):
        return self.db.query(Product).all()

    def findByArticle(self, article):
        return self.db.query(Product).filter_by(
            article=article
        ).first()

    def findBelowMin(self):
        products = self.findAll()

        return [
            product for product in products
            if product.isBelowMin()
        ]
