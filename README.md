# DIS MAN API

Afet uygulamasının sunucusu: FastAPI + SQL Server Express.

## Çalıştırma (en kolay yol)

1. `.env` dosyasında `API_KEY` olsun (örnek için `.env.example`).
2. SQL Server Express (`SQLEXPRESS`) açık olsun.
3. **`calistir.bat` dosyasına çift tıklayın.** Betik:
   - sanal ortamı ve eksik paketleri (uvicorn dahil) kurar,
   - sunucuyu `http://127.0.0.1:8000` adresinde başlatır.
4. Sunucu açılırken veritabanını kendisi kontrol eder:
   - `dismanagerDB` ya da tablolar **yoksa** `script.sql` çalıştırılır,
   - **varsa kayıtlı verilere dokunulmaz**, yalnızca yeni tablolar (ör. `USER_SESSIONS`) eklenir.
5. Denemek için: http://127.0.0.1:8000/docs (sağ üstte **Authorize** → `API_KEY`).
   Bağlantı durumu: http://127.0.0.1:8000/health

Elle çalıştırmak isterseniz:
```
.venv\Scripts\activate
pip install -r requirements.txt
cd src
uvicorn main_api:app --host 0.0.0.0 --port 8000 --reload
```

**Dikkat:** `script.sql`'i elle (SSMS'te F5) çalıştırmak tüm tabloları silip yeniden kurar.

Tüm uçlar `X-API-KEY` başlığı ister. Yalnızca `GET /` ve `GET /health` açıktır.
Flutter web (Chrome) için `localhost` kaynaklı isteklere CORS izni verilir.

## Uçlar

| Konu | Uçlar |
|---|---|
| Giriş | `POST /auth/register`, `POST /auth/login` (telefon + şifre, `remember: true` ile oturum anahtarı döner), `POST /auth/session` (anahtarla otomatik giriş), `POST /auth/logout` |
| Sözlükler | `GET /lookups` |
| Profil | `GET /users/{id}`, `GET/POST /users/{id}/address`, `GET/POST /users/{id}/illnesses`, `GET/POST /users/{id}/medicines`, `POST /users/{id}/medicines/{user_medID}/delete`, `GET/POST /users/{id}/pets`, `POST /users/{id}/pets/{petID}/delete`, `POST /users/{id}/location`, `GET /users/{id}/prep`, `POST /users/{id}/prep/{kod}/complete` |
| Aile | `GET /users/{id}/family`, `POST /users/{id}/family/send-code`, `POST /users/{id}/family`, `POST /family/{familyID}/status`, `POST /family/{familyID}/illnesses`, `POST /family/{familyID}/delete` |
| Deprem çantası | `GET /users/{id}/bag`, `GET /users/{id}/bag/alerts`, `POST /users/{id}/bag/{item_code}` |
| Anlık bildirim | `GET /reports/types`, `POST /users/{id}/reports`, `GET /users/{id}/reports`, `POST /reports/{reportID}/cancel`, `GET /reports` (panel) |
| İhtiyaç | `GET/POST /users/{id}/needs`, `POST /needs/{needID}/advance`, `POST /needs/{needID}/status/{kod}`, `GET /needs` (panel) |
| Tehlikeler | `GET /hazards`, `POST /hazards`, `POST /hazards/{id}/confirm`, `POST /hazards/{id}/resolve` |
| Sel ve triaj | `GET/POST /flood-reports`, `GET/POST /triage` |
| Gönüllü | `GET/POST /users/{id}/volunteer`, `POST /users/{id}/volunteer/leave`, `POST /users/{id}/volunteer/skills`, `POST /users/{id}/volunteer/skills/{skillID}/certificate`, `POST /admin/volunteers/{id}/skills/{skillID}/verify`, `POST /users/{id}/volunteer/equipment` |
| Çağrılar | `GET /users/{id}/calls`, `GET /calls`, `POST /calls`, `POST /calls/{callID}/accept`, `.../complete`, `.../release`, `.../dismiss` |
| İçerik (CSV) | `GET /content/first-aid`, `/content/gathering-areas`, `/content/nearby`, `/content/simulation`, `/content/need-items`, `/content/bag-catalog` |

## Veri nerede?

- **Veritabanı (`script.sql`)**: kullanıcılar, aile, hastalıklar, ilaçlar, evcil hayvanlar, adres, konum,
  doğrulama kodları, gönüllüler, çağrılar, anlık bildirimler, ihtiyaç talepleri, tehlikeler, sel ve triaj
  kayıtları, çanta işaretleri ve son kullanma tarihleri.
- **CSV (`data/`)**: değişmeyen içerikler. Çanta ürün kataloğu, ilk yardım adımları, toplanma alanları
  ve ekipmanları, eczane/hastane listesi, simülasyon adımları, ihtiyaç kalemleri.

## Bilinmesi gerekenler

- **SMS gönderilmiyor.** Doğrulama kodu demo için yanıtta `demo_code` olarak döner. SMS servisi
  bağlanınca `.env` içinde `SMS_DEMO=0` yapın.
- **Oturum anahtarı (token) yok.** Uçlar kullanıcıyı adresteki `{id}` ile tanır, koruma `X-API-KEY`
  ile yapılır. Gerçek kullanımda girişten sonra token (JWT) eklenmeli.
- CSV'deki yer ve koordinatlar örnektir.

## Test

SQL Server olmadan, geçici bir SQLite veritabanıyla bütün uçları dener:
```
python tests\test_api.py
```

Şema `tools\schema.py` içinde tanımlı. Değiştirirseniz `python tools\schema.py` ile `script.sql` yeniden üretilir.
