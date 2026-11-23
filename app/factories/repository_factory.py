from app.repositories import (
    UserRepository,
    ProductRepository,
    SaleRepository,
    SupplyRepository,
    NotificationRepository,
    ReportRepository,
    SupplierOrderRepository
)


class RepositoryFactory:

    def __init__(self, db):
        self.db = db

    def createUserRepository(self):
        return UserRepository(self.db)

    def createProductRepository(self):
        return ProductRepository(self.db)

    def createSaleRepository(self):
        return SaleRepository(self.db)

    def createSupplyRepository(self):
        return SupplyRepository(self.db)

    def createNotificationRepository(self):
        return NotificationRepository(self.db)

    def createSupplierOrderRepository(self):
        return SupplierOrderRepository(self.db)

    def createReportRepository(self):
        return ReportRepository()