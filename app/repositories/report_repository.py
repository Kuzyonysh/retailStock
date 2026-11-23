from app.repositories.interfaces.report_repository import IReportRepository


class ReportRepository(IReportRepository):

    def save(self, report):
        raise NotImplementedError(
            "Сохранение отчётов пока не реализовано"
        )
