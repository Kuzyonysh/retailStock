from abc import ABC, abstractmethod


class IReportController(ABC):

    @abstractmethod
    def generateDailyReport(self, start, end):
        pass

    @abstractmethod
    def getReorderList(self):
        pass