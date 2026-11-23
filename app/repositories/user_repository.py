from app.models.user import User
from app.repositories.interfaces.user_repository import IUserRepository


class UserRepository(IUserRepository):

    def __init__(self, db):
        self.db = db

    def save(self, entity):
        self.db.add(entity)

    def findById(self, id):
        return self.db.get(User, id)

    def findAll(self):
        return self.db.query(User).all()

    def findByLogin(self, login):
        return self.db.query(User).filter_by(
            login=login
        ).first()
