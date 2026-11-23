from app.factories.service_factory import ServiceFactory

from app.controllers.auth_controller import AuthController
from app.controllers.cashier_controller import CashierController
from app.controllers.admin_controller import AdminController
from app.controllers.report_controller import ReportController


class ControllerFactory:
    def __init__(self, db):
        self.serviceFactory = ServiceFactory(db)

    def createAuthController(self):
        authService = self.serviceFactory.createAuthService()
        return AuthController(authService)

    def createCashierController(self):
        stockService = self.serviceFactory.createStockService()
        saleService = self.serviceFactory.createSaleService()

        return CashierController(stockService, saleService)

    def createAdminController(self):
        stockService = self.serviceFactory.createStockService()
        return AdminController(stockService)

    def createReportController(self):
        reportService = self.serviceFactory.createReportService()
        return ReportController(reportService)
