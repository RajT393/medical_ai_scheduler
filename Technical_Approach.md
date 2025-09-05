# Technical Approach — Medical AI Scheduling Agent

## Architecture Overview
- **UI**: Gradio chat interface with quick views for schedule and patient lookup.
- **Agent**: `SchedulingAgent` orchestrates the flow with a simple state machine; optionally calls **Gemini 1.5 Flash** to extract structured fields.
- **Data**: CSV (`patients.csv`) simulates EMR; Excel (`doctors_schedule.xlsx`) holds calendar slots.
- **Business Logic**: New patients get **60 minutes**, returning patients **30 minutes**.
- **Integrations**:
  - **Email** via SMTP (fallback to `.eml` files).
  - **SMS** via Twilio (fallback to `.txt` files).
  - **Calendly (simulated)**: booking performed directly in Excel; ICS file is generated.
  - **Forms**: Intake PDF attached to confirmation emails.

## Framework Choice: LangGraph/LangChain vs ADK
I selected **LangChain + Gemini (optional)** with a **custom state machine** instead of full LangGraph to keep the MVP reliable and dependency-light. The agent runs with or without an API key and remains deterministic for demo purposes. LangGraph can be introduced if deeper multi-agent orchestration or tool routing/parallelism is required.

## Integration Strategy
- **Patient Data**: `PatientDB` handles lookup/add to CSV.
- **Calendar**: `calendar_tools.py` ensures safe booking and computes end time; prevents double-booking and writes back to Excel.
- **Communication**: `export_tools.py` sends email/SMS (or saves to files) and attaches ICS + intake PDF.
- **Exports**: Appointment workbook and daily summary saved under `outputs/reports/`.

## Challenges & Solutions
- **LLM reliability**: Added regex fallback and explicit prompts.
- **Time handling**: All durations computed deterministically; timezone set to **Asia/Kolkata**.
- **Demo friendliness**: No external keys required; files are written locally for verification.
- **No-show mitigation**: Three reminders generated at 48h, 24h, and 2h before the visit with actionable questions in 2nd/3rd messages.

## Edge Cases
- Missing fields → agent asks only for what’s missing.
- Slot contention → safe booking check; user asked to pick another time.
- Unconfigured email/SMS → file fallbacks keep the flow complete.

## Next Steps (beyond MVP-1)
- Add patient eligibility check and copay estimate.
- Incorporate insurance validation API.
- Add reschedule/cancel flows and waitlist auto-fill.
- Replace Excel with a transactional DB + ICS/iCal sync.
