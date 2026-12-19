#main_api.py
from fastapi.security import APIKeyHeader
import os
from dotenv import load_dotenv
from pydantic import BaseModel, Field
import database
from pathlib import Path
from fastapi import(
    FastAPI,
    Security,
    HTTPException
)

load_dotenv()

API_KEY = os.getenv("API_KEY")

api_key_header = APIKeyHeader(name="X-API-KEY", auto_error=False)

def verify_api_key(key: str = Security(api_key_header)):
    if key != API_KEY:
        raise HTTPException(
            status_code=401,
            detail="Incorrect API Key."
        )
    return key

app = FastAPI(title="Acro API")
db = database.Database()

@app.get("/")
def main_page():
    return{"msg": "DIS MAN API Running"}




