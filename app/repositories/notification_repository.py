from app.models.notification import Notification
from app.repositories.interfaces.notification_repository import INotificationRepository


class NotificationRepository(INotificationRepository):

    def __init__(self, db):
        self.db = db

    def save(self, entity):
        self.db.add(entity)

    def findById(self, id):
        return self.db.get(Notification, id)

    def findAll(self):
        return self.db.query(Notification).all()

    def findUnreadByProduct(self, productId):
        return self.db.query(Notification).filter_by(
            product_id=productId,
            is_read=False
        ).all()