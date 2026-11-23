from abc import ABC, abstractmethod


class IReportRepository(ABC):

    @abstractmethod
    def save(self, report):
        pass