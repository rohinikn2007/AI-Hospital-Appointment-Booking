# AI Appointment Booking — Team NOVIX

A hackathon-ready starter prototype with React + TypeScript frontend, Flask API and SQLite database.

## Requirements
- Python 3.10+
- Node.js 18+ (LTS)
- VS Code

## Run on Windows

### 1. Start backend
Open VS Code, open this project folder, then open Terminal:

```powershell
cd backend
py -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

Leave this terminal running. API: http://127.0.0.1:5000/api/health

If PowerShell blocks activation, use:
```powershell
venv\Scripts\python.exe -m pip install -r requirements.txt
venv\Scripts\python.exe app.py
```

### 2. Start frontend
Open a SECOND terminal in VS Code:

```powershell
cd frontend
npm install
npm run dev
```

Open the localhost URL shown by Vite (usually http://localhost:5173).

## Included
- Responsive teal/blue healthcare interface
- Doctor directory and department search
- Symptom-to-department recommendation fallback
- Booking calendar and available slots
- Patient records and appointment history by phone number
- Doctor appointments dashboard and consultation notes
- Automatic invoice record after booking
- Basic check-up and emergency guidance
- Admin add-doctor form (demo)

## Demo notes / production limitations
This is a student hackathon prototype. Doctor dashboard selection is demo access, not secure authentication. The symptom matcher is a simple fallback, not a medical AI or diagnosis. Invoice print uses the browser print dialog; choose Save as PDF. Do not use real patient data in this demo. Before real deployment, add secure login, password hashing, authorization, audit logs, encryption, validated medical AI, payment integration and a privacy/security review.

Database file `backend/hospital.db` is created automatically when Flask starts.
