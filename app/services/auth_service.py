import hashlib
import secrets

from fastapi import HTTPException


def hash_pw(password):
    return hashlib.sha256(("rs$" + password).encode()).hexdigest()


class AuthService:

    tokens = {}

    def __init__(self, userRepo):
        self.userRepo = userRepo

    def login(self, login, password):
        user = self.userRepo.findByLogin(login)

        if not user or user.password_hash != hash_pw(password):
            raise HTTPException(
                status_code=401,
                detail="Неверный логин или пароль"
            )

        token = secrets.token_hex(16)
        AuthService.tokens[token] = user.id

        return {
            "token": token,
            "login": user.login,
            "name": user.login,
            "role": user.role
        }

    def getUser(self, token):
        userId = AuthService.tokens.get(token)

        user = self.userRepo.findById(userId) if userId else None

        if not user:
            raise HTTPException(401, "Требуется вход")

        return user
