# Demo Script (3–5 minutes)

1. **Intro (10s)** — “This is a working AI scheduling agent that reduces no‑shows and admin overhead.”
2. **UI Tour (20s)** — Show chat, quick views for schedule/patients.
3. **Flow (2m)**
   - User: “Hi” → Agent greets and lists required fields.
   - Paste patient details in one message (first/last name, DOB, doctor, location, email, phone, insurance, reason).
   - Agent returns available slots → choose `10:30`.
   - Agent confirms, you reply “yes” to send notifications/export.
4. **Artifacts (1m)**
   - Open `outputs/emails/` to show **.eml** and **.ics**.
   - Open `outputs/reports/` to show appointment and daily summary Excel files.
   - Show `outputs/reminders.csv` with 3 reminders.
5. **Edge Case (20s)** — Try booking an already booked slot; agent handles it.
6. **Wrap (10s)** — Mention optional real SMTP/Twilio and next steps.
