
from fastapi import FastAPI
from sqlalchemy import text

from app.database import engine
from app.routers import auth
from app.routers import profile
from app.routers import income
from app.routers import expense
from app.routers import loan
from app.routers import risk
from app.routers import simulator




app = FastAPI(title="EMI Guardian API")
app.include_router(auth.router)
app.include_router(profile.router)
app.include_router(income.router)
app.include_router(expense.router)
app.include_router(loan.router)
app.include_router(risk.router)
app.include_router(simulator.router)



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
