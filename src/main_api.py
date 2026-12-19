# main_api.py
"""DIS MAN API: afet yönetimi uygulamasının sunucusu.

Çalıştırma (src klasöründe):  uvicorn main_api:app --reload
Belgeler:                      http://127.0.0.1:8000/docs
Tüm uçlar X-API-KEY başlığı ister (değer .env içindeki API_KEY)."""
from dotenv import load_dotenv

load_dotenv()

from fastapi import FastAPI, Security  # noqa: E402

from deps import verify_api_key  # noqa: E402
from routers import auth, bag, content, family, field, lookups, users, volunteers  # noqa: E402

app = FastAPI(title="DIS MAN API", version="1.0.0")

_protected = [Security(verify_api_key)]
for module in (auth, lookups, users, family, bag, field, volunteers, content):
    app.include_router(module.router, dependencies=_protected)


@app.get("/")
def main_page():
    return {"msg": "DIS MAN API Running"}
