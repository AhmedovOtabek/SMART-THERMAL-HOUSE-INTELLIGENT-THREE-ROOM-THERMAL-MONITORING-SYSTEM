# Smart Thermal House

Uch xonali uy uchun ESP32 + FastAPI + React asosidagi monitoring va issiqlik modeli.

## Tez boshlash (Windows PowerShell)

1. Backend:
```powershell
cd backend
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
$env:DEMO_MODE='true'
python -m uvicorn app:app --reload --host 0.0.0.0 --port 8000
```
2. Frontend (yangi terminal):
```powershell
cd frontend
npm install
npm run dev
```
3. Brauzerda Vite ko‘rsatgan manzilni oching. API hujjati: `http://localhost:8000/docs`.

Demo ma'lumotlar sensor ma'lumoti emasligi API/UI da alohida belgilanadi. ESP32 firmware`ni ulab, `DEMO_MODE=false` qiling. Qurilmadan haroratlar `POST /api/telemetry` ga yuboriladi.

## Model
Statsionar tenglamalar: xona i uchun `(ΣKij + Kie)Ti - ΣKijTj = Qi + Kie*Te`.
`A\T=B` (MATLAB/Octave). Dinamik model: `Ci*dTi/dt = Qi + ΣKij(Tj-Ti)+Kie(Te-Ti)`. Harorat o‘lchovi `T`, issiqlik manbai `Q` (W) alohida kattaliklardir. Boshlang‘ich K va Q qiymatlari taxminiy; natijani fizik uy uchun kalibrlash kerak.

## Ulanish
DS18B20larning DQ liniyalarini birgalikda GPIO 4 ga, 4.7 kΩ pull-up rezistor bilan 3.3 V ga ulang; har sensorning VDD=3.3V, GND umumiy. Qurilma ROM manzillari bo‘yicha 4 ta sensorni ketma-ket aniqlaydi: 1–3 xona, 4 tashqi muhit. OLED I2C: SDA GPIO21, SCL GPIO22. Rele IN GPIO26, status LED GPIO2. Ventilyatorlarni ESP32 pinidan quvvatlamang: alohida mos 5V manbai, tranzistor/MOSFET va flyback diod ishlating. Rele orqali faqat past kuchlanishli maket isitkichini boshqaring; tarmoq kuchlanishiga ulamang. ESP32 va tashqi manba GND umumiy bo‘lsin.

## API
- `GET /api/status`: joriy holat, manba, model, setpoint/heater.
- `GET /api/history?limit=240`: SQLite tarix.
- `POST /api/telemetry`: `{"rooms":[t1,t2,t3],"outside":te}`; harorat validatsiyalanadi.
- `POST /api/control`: setpointlar va `enabled`.
- `POST /api/experiments`: tajriba parametrlarini hisoblab saqlaydi.

Boshqaruvda sensor stale/xato bo‘lsa barcha relelar o‘chiq; maksimal harorat 35°C. Bu o‘quv maketi uchun boshqaruv, sertifikatlangan termostat o‘rnini bosmaydi.

## Tuzilma
- `frontend/` Vite, React, TypeScript paneli va interaktiv SVG uy.
- `backend/` FastAPI, SQLite, statsionar/dinamik hisob va demo generator.
- `esp32/` Arduino firmware.
- `matlab/` MATLAB/Octave statik/dinamik model.
- `experiments/` tajriba namunalari.
- `documentation/` loyiha tavsifi va sxema.


