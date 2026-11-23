from app.factories.repository_factory import RepositoryFactory

from app.services.auth_service import AuthService
from app.services.stock_service import StockService
from app.services.sale_service import SaleService
from app.services.report_service import ReportService


class ServiceFactory:

    def __init__(self, db):
        self.db = db
        self.repositoryFactory = RepositoryFactory(db)

    def createAuthService(self):
        userRepo = self.repositoryFactory.createUserRepository()

        return AuthService(userRepo)

    def createStockService(self):
        productRepo = self.repositoryFactory.createProductRepository()
        supplyRepo = self.repositoryFactory.createSupplyRepository()
        notificationRepo = (
            self.repositoryFactory.createNotificationRepository()
        )

        orderRepo = self.repositoryFactory.createSupplierOrderRepository()

        return StockService(
            productRepo,
            supplyRepo,
            notificationRepo,
            orderRepo,
            self.db
        )

    def createSaleService(self):
        productRepo = self.repositoryFactory.createProductRepository()
        saleRepo = self.repositoryFactory.createSaleRepository()
        notificationRepo = self.repositoryFactory.createNotificationRepository()

        return SaleService(
            productRepo,
            saleRepo,
            notificationRepo,
            self.db
        )

    def createReportService(self):
        saleRepo = self.repositoryFactory.createSaleRepository()
        productRepo = self.repositoryFactory.createProductRepository()

        return ReportService(
            saleRepo,
            productRepo
        )