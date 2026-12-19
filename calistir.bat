@echo off
REM DIS MAN API'yi calistirir. Cift tiklamaniz yeterli.
cd /d "%~dp0"

if not exist ".env" (
  echo [HATA] .env dosyasi yok. .env.example dosyasini .env olarak kopyalayip API_KEY yazin.
  pause
  exit /b 1
)

if not exist ".venv\Scripts\python.exe" (
  echo Sanal ortam kuruluyor...
  python -m venv .venv || (echo [HATA] Python bulunamadi. & pause & exit /b 1)
)

echo Paketler kontrol ediliyor...
".venv\Scripts\python.exe" -m pip install --disable-pip-version-check -q -r requirements.txt
if errorlevel 1 (
  echo [HATA] Paketler kurulamadi. Internet baglantinizi kontrol edin.
  pause
  exit /b 1
)

echo.
echo API baslatiliyor:  http://127.0.0.1:8000/docs
echo Durdurmak icin bu pencerede Ctrl+C basin.
echo.
cd src
"..\.venv\Scripts\python.exe" -m uvicorn main_api:app --host 0.0.0.0 --port 8000 --reload
pause
