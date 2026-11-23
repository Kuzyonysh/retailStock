from app.controllers.interfaces.auth_controller import IAuthController


class AuthController(IAuthController):
    def __init__(self, authService):
        self.authService = authService

    def login(self, login, password):
        return self.authService.login(login, password)

    def getUser(self, token):
        return self.authService.getUser(token)
