# Medical AI Scheduling Agent

A production-style demo of a medical appointment scheduling AI agent. It greets patients, looks them up in a CSV (simulated EMR), classifies new vs returning, books smart 60/30-min slots from an Excel-based calendar, emails/SMS confirmations with intake forms attached, exports Excel reports, and stages 3 automated reminders.

## Highlights
- **LLM-powered** (Gemini 1.5 Flash) extraction of patient details with robust regex fallback
- **Deterministic fallback** ensures the demo works without API keys
- **Calendar** stored in `data/doctors_schedule.xlsx` with safe booking and ICS export
- **Emails** saved as `.eml` files if SMTP creds are absent (so the demo always works)
- **SMS** saved as `.txt` if Twilio creds are absent
- **Reminders** staged to `outputs/reminders.csv`
- **Modern UI** built with Gradio, plus quick views for slots/patient lookups
- **Testing** via `pytest`

## Setup (Windows/macOS/Linux)
1. Make a copy of `.env.example` as `.env` and fill values (optional for demo).
2. Create a venv and install requirements:
   ```bash
   python -m venv .venv
   . .venv/bin/activate  # on Windows: .venv\Scripts\activate
   pip install -r requirements.txt
   ```
3. Run the app:
   ```bash
   python src/interface/gradio_app.py
   ```

> If you don't provide SMTP/Twilio keys, emails/SMS are saved to `outputs/emails/` for inspection.

## Folder Structure
```
medical_ai_scheduler/
├── data/
│   ├── patients.csv
│   ├── doctors_schedule.xlsx
│   └── forms/
│       └── New Patient Intake Form.pdf
├── outputs/
│   ├── emails/
│   └── reports/
├── src/
│   ├── agents/
│   │   └── scheduling_agent.py
│   ├── tools/
│   │   ├── database_tools.py
│   │   ├── calendar_tools.py
│   │   └── export_tools.py
│   └── interface/
│       └── gradio_app.py
├── tests/
│   ├── test_components.py
│   └── test_agent.py
├── .env.example
├── requirements.txt
├── README.md
├── Technical_Approach.md
├── Technical_Approach.pdf
├── DEMO_SCRIPT.md
└── run_project.bat
```

## Demo Flow
1. Start the chat with “Hi”.
2. Provide required fields (first/last name, DOB, doctor, location, email, phone, insurance, reason).
3. Agent suggests slots → choose a time (e.g., `10:30`).
4. Confirm “yes” to send confirmations and export reports.
5. Check `outputs/` for generated files.

## Tests
```bash
pytest -q
```

## Notes
- Timezone is Asia/Kolkata by default.
- ICS files are attached to confirmation emails.
- The intake PDF you provided is attached automatically.
