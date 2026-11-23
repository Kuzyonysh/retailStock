from app.controllers.interfaces.report_controller import IReportController


class ReportController(IReportController):

    def __init__(self, reportService):
        self.reportService = reportService

    def generateDailyReport(self, start, end):
        return self.reportService.generateDailyReport(
            start,
            end
        )

    def getReorderList(self):
        return self.reportService.getReorderList()