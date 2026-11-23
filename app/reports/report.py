
from datetime import date


class Report:
    def __init__(self, periodStart: date, periodEnd: date):
        self.periodStart = periodStart
        self.periodEnd = periodEnd

    def generate(self):
        raise NotImplementedError


class SalesReport(Report):
    def getTopProducts(self):
        raise NotImplementedError


class OrderReport(Report):
    def getItemsToOrder(self):
        raise NotImplementedError
