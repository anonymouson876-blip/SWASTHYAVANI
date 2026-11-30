# SWASTHYAVANI starter project

## Run on Windows
1. Extract this ZIP.
2. Open the extracted `SWASTHYAVANI` folder in VS Code.
3. VS Code → Terminal → New Terminal.
4. Run these commands one by one:

```powershell
py -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --reload
```

5. Open Chrome or Edge and visit http://127.0.0.1:8000

## Files
- `main.py`: Python FastAPI backend and demo rule-based guidance
- `requirements.txt`: Python packages
- `static/index.html`: app structure
- `static/style.css`: responsive design
- `static/app.js`: language, microphone, API call and speech output

## Important
This is a hackathon demonstration, not a clinical triage or diagnostic system. The level is selected by the user. A small list of emergency phrases can trigger an emergency warning, but it cannot detect every emergency. No medicine or dosage is recommended. Do not use this prototype to make real medical decisions. Seek a qualified healthcare professional for medical concerns and emergency services for urgent symptoms.

Browser speech recognition varies by browser/device and may require internet and microphone permission. If unavailable, type symptoms instead.
