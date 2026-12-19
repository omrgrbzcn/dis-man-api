# DIS MAN API

Afet uygulamasının sunucusu: FastAPI + SQL Server Express.

## Kurulum

1. Sanal ortamı açın ve paketleri kurun:
   ```
   .venv\Scripts\activate
   pip install -r requirements.txt
   ```
2. `.env` dosyasında `API_KEY` olsun (örnek için `.env.example`).
3. Veritabanını kurun. İki yol var:
   - SSMS'te `script.sql` dosyasını açıp **F5** ile çalıştırın, ya da
   - `python src\database.py`
   
   **Dikkat:** betik `dismanagerDB` içindeki tabloları silip yeniden oluşturur.
4. Sunucuyu başlatın:
   ```
   cd src
   uvicorn main_api:app --reload
   ```
5. Tüm uçları denemek için: http://127.0.0.1:8000/docs
   (Sağ üstteki **Authorize** düğmesine `API_KEY` değerini yazın.)

Tüm uçlar `X-API-KEY` başlığı ister. Yalnızca `GET /` açıktır.

## Uçlar

| Konu | Uçlar |
|---|---|
| Giriş | `POST /auth/register`, `POST /auth/login` (telefon + şifre) |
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
