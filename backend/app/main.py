
from fastapi import FastAPI
from sqlalchemy import text

from app.database import engine
from app.routers import auth

app = FastAPI(title="EMI Guardian API")
app.include_router(auth.router)


@app.get("/")
def root():
    return {"message": "EMI Guardian API is running"}


@app.get("/health/db")
def database_health():
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
        return {"database": "connected"}
    except Exception as e:
        return {"database": "error", "details": str(e)}
