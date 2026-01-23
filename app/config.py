from pydantic import BaseModel


class Settings(BaseModel):
    database_url: str = "sqlite:///./metaontosync.db"
    user_agent: str = "MetaOntoSync/1.0 (contact: muhammad-usman.asgher@etu.univ-lyon1.fr)"


settings = Settings()
