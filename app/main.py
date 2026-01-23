from fastapi import FastAPI

from app.api.routes import router as api_router
from app.db import engine
from app.models import Base
from app.ui.routes import router as ui_router


def create_app() -> FastAPI:
    app = FastAPI(title="MetaOntoSync")
    app.include_router(api_router)
    app.include_router(ui_router)

    @app.on_event("startup")
    def startup() -> None:
        Base.metadata.create_all(bind=engine)

    return app


app = create_app()
