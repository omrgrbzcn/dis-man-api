# main_api.py
"""DIS MAN API: afet yönetimi uygulamasının sunucusu.

Çalıştırma: proje klasöründeki calistir.bat'a çift tıkla
(ya da src klasöründe: uvicorn main_api:app --host 0.0.0.0 --port 8000 --reload)
Belgeler:   http://127.0.0.1:8000/docs
Tüm uçlar X-API-KEY başlığı ister (değer .env içindeki API_KEY)."""
from contextlib import asynccontextmanager

from dotenv import load_dotenv

load_dotenv()

from fastapi import FastAPI, Security  # noqa: E402
from fastapi.middleware.cors import CORSMiddleware  # noqa: E402

from deps import db, verify_api_key  # noqa: E402
from routers import auth, bag, content, family, field, lookups, users, volunteers  # noqa: E402


@asynccontextmanager
async def lifespan(app: FastAPI):
    try:
        print(db.ensure_ready())
    except Exception as error:  # Sunucu yine açılsın; hata /health'te görünür.
        app.state.db_error = str(error)
        print("VERİTABANINA BAĞLANILAMADI:", error)
        print("SQL Server (SQLEXPRESS) çalışıyor mu? .env içindeki DB_SERVER doğru mu?")
    yield


app = FastAPI(title="DIS MAN API", version="1.1.0", lifespan=lifespan)

# Flutter web (Chrome) başka bir adresten istek attığı için gerekli.
app.add_middleware(
    CORSMiddleware,
    allow_origin_regex=r"https?://(localhost|127\.0\.0\.1)(:\d+)?",
    allow_methods=["*"],
    allow_headers=["*"],
)

_protected = [Security(verify_api_key)]
for module in (auth, lookups, users, family, bag, field, volunteers, content):
    app.include_router(module.router, dependencies=_protected)


@app.get("/")
def main_page():
    return {"msg": "DIS MAN API Running"}


@app.get("/health")
def health():
    """Uygulama sunucuya ulaşabiliyor mu, veritabanı bağlı mı? (Anahtar istemez.)"""
    error = getattr(app.state, "db_error", None)
    if error is None:
        try:
            with db.session() as s:
                s.scalar("SELECT 1 AS [ok]")
        except Exception as e:
            error = str(e)
    return {"api": "ok", "database": "ok" if error is None else "hata", "detail": error}
