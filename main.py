from fastapi import FastAPI, Depends
from sqlalchemy.orm import Session
from pydantic import BaseModel, HttpUrl
from database import Base, engine, get_db
from routes import crud
import secrets, string
import models

app = FastAPI()

app.include_router(crud.router)