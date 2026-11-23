
from fastapi import Depends, Header, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.factories.controller_factory import ControllerFactory


def getAuthController(db: Session = Depends(get_db)):
    factory = ControllerFactory(db)
    return factory.createAuthController()


def getCashierController(db: Session = Depends(get_db)):
    factory = ControllerFactory(db)
    return factory.createCashierController()


def getAdminController(db: Session = Depends(get_db)):
    factory = ControllerFactory(db)
    return factory.createAdminController()


def getReportController(db: Session = Depends(get_db)):
    factory = ControllerFactory(db)
    return factory.createReportController()


def getCurrentUser(
    token: str = Header(None, alias="X-Token"),
    controller=Depends(getAuthController)
):
    if not token:
        raise HTTPException(
            status_code=401,
            detail="Требуется вход"
        )

    return controller.getUser(token)


def getAdmin(user=Depends(getCurrentUser)):
    if user.role != "admin":
        raise HTTPException(
            status_code=403,
            detail="Только для администратора"
        )

    return user
