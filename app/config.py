from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    DB_NAME : str 
    DB_USER : str
    DB_PASSWORD : str 
    DB_PORT : str 
    HOST : str 

    # jwt credentials

    ACCESS_TOKEN_EXPIRE_MINUTES : int
    SECRET_KEY : str 
    ALGORITHM  : str 

    model_config = SettingsConfigDict(env_file=".env", extra= "ignore", env_file_encoding="utf-8")

settings = Settings() 

