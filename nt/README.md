# NT — Enterprise Finance Management Demo

## Demo credentials
- Super Admin: `superadmin@nt.demo` / `NT@123`
- Business Admin: `admin@nt.demo` / `NT@123`
- Travel Agent: `ta@nt.demo` / `NT@123`
- Legacy demo owner: `owner@nt.demo` / `NT@123`
- OTP: `428197`

## Windows 11 setup
1. Install Node.js 20+, Python 3.11+, Android Studio and an Android emulator.
2. From the repository root:
   ```powershell
   cd nt\backend
   py -m pip install -r requirements.txt
   py app\seed_database.py
   py -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
   ```
3. Open `http://localhost:8000/docs` for Swagger.
4. In another terminal:
   ```powershell
   cd nt\apps\mobile
   Copy-Item .env.example .env
   npm install
   npm run android
   ```
5. Android emulator API URL should remain `http://10.0.2.2:8000/api/v1`. For a physical device, set the Windows PC LAN IP in `.env`.

## Reset demo data
```powershell
cd nt\backend
py app\seed_database.py
```

JSON file storage is development-only. The repository interfaces are structured for later PostgreSQL/SQLAlchemy replacement.

## Notes
- WhatsApp debt-collection sending is disabled.
- CIBIL values are fictional demo data.
- Interest-free verified demonstration schedules are used.
- Confirmed payments are protected by Idempotency-Key replay behavior.
- JSON storage is for local development only. Docker Compose includes PostgreSQL and Redis services for future migration.
- Native contacts, camera, push, SMS, WhatsApp, CIBIL and app-store integrations require provider credentials or platform-specific development builds.
