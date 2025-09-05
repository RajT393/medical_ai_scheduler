from __future__ import annotations
import os, smtplib, mimetypes, phonenumbers
from email.message import EmailMessage
from pathlib import Path
from typing import List, Dict, Optional
import pandas as pd
from dotenv import load_dotenv

from .calendar_tools import generate_ics

BASE = Path(__file__).resolve().parents[2]
OUTPUTS = BASE / "outputs"
DATA = BASE / "data"
FORMS = DATA / "forms"
REPORTS = OUTPUTS / "reports"
EMAILS = OUTPUTS / "emails"
REPORTS.mkdir(parents=True, exist_ok=True)
EMAILS.mkdir(parents=True, exist_ok=True)

load_dotenv(BASE / ".env")

def export_appointment_excel(appointment: Dict, patient: Dict, path: Optional[Path]=None) -> Path:
    df = pd.DataFrame([{**appointment, **{f"patient_{k}": v for k,v in patient.items()}}])
    path = path or (REPORTS / f"appointment_{appointment['date']}_{appointment['start_time'].replace(':','')}_{patient['patient_id']}.xlsx")
    with pd.ExcelWriter(path, engine="xlsxwriter") as writer:
        df.to_excel(writer, index=False, sheet_name="Appointment")
    return path

def export_daily_summary(date: str) -> Path:
    # scan schedule and create a summary for the date
    from .calendar_tools import _load_schedule
    sched = _load_schedule()
    day = sched[sched['date'] == date]
    path = REPORTS / f"daily_summary_{date}.xlsx"
    with pd.ExcelWriter(path, engine="xlsxwriter") as writer:
        day.to_excel(writer, index=False, sheet_name="Schedule")
    return path

def _send_email(to: str, subject: str, body: str, attachments: Optional[List[Path]]=None):
    host = os.getenv("SMTP_HOST")
    port = int(os.getenv("SMTP_PORT", "587"))
    user = os.getenv("SMTP_USERNAME")
    pwd = os.getenv("SMTP_PASSWORD")
    from_hdr = os.getenv("SMTP_FROM", user or "no-reply@example.com")
    if not (host and user and pwd):
        # Save to file instead of sending for demo
        fallback = EMAILS / f"EMAIL_{subject.replace(' ','_')}_{to}.eml"
        msg = EmailMessage()
        msg['To'] = to
        msg['From'] = from_hdr
        msg['Subject'] = subject
        msg.set_content(body)
        for att in attachments or []:
            ctype, _ = mimetypes.guess_type(str(att))
            maintype, subtype = (ctype or "application/octet-stream").split('/',1)
            with open(att, 'rb') as f:
                msg.add_attachment(f.read(), maintype=maintype, subtype=subtype, filename=att.name)
        with open(fallback, 'wb') as f:
            f.write(bytes(msg))
        return fallback

    msg = EmailMessage()
    msg['To'] = to
    msg['From'] = from_hdr
    msg['Subject'] = subject
    msg.set_content(body)
    for att in attachments or []:
        ctype, _ = mimetypes.guess_type(str(att))
        maintype, subtype = (ctype or "application/octet-stream").split('/',1)
        with open(att, 'rb') as f:
            msg.add_attachment(f.read(), maintype=maintype, subtype=subtype, filename=att.name)

    with smtplib.SMTP(host, port) as smtp:
        smtp.starttls()
        smtp.login(user, pwd)
        smtp.send_message(msg)
    return None

def _send_sms(to: str, body: str):
    from twilio.rest import Client
    sid = os.getenv("TWILIO_ACCOUNT_SID")
    token = os.getenv("TWILIO_AUTH_TOKEN")
    frm = os.getenv("TWILIO_FROM")
    if not (sid and token and frm):
        # Save to file for demo
        sms_file = EMAILS / f"SMS_{to}.txt"
        with open(sms_file, 'a', encoding='utf-8') as f:
            f.write(body + "\n---\n")
        return sms_file
    client = Client(sid, token)
    client.messages.create(to=to, from_=frm, body=body)
    return None

def send_confirmation(patient: Dict, appointment: Dict, attach_forms: bool=True):
    clinic = os.getenv("CLINIC_NAME", "Your Clinic")
    subject = f"{clinic}: Appointment confirmed on {appointment['date']} at {appointment['start_time']}"
    body = f"""Dear {patient['first_name']} {patient['last_name']},

Your appointment is confirmed.

Doctor: {appointment['doctor_name']}
Date: {appointment['date']}
Time: {appointment['start_time']} - {appointment['end_time']}
Location: {appointment['location']}

Please arrive 10 minutes early. Reply to this email if you need to reschedule.

Regards,
{clinic}
"""
    attachments = []
    # ICS attachment
    ics_content = generate_ics(appointment)
    ics_path = EMAILS / f"appointment_{appointment['date']}_{appointment['start_time'].replace(':','')}.ics"
    with open(ics_path, 'w', encoding='utf-8') as f:
        f.write(ics_content)
    attachments.append(ics_path)

    if attach_forms:
        # Attach all PDFs from forms
        for form in FORMS.glob("*.pdf"):
            attachments.append(form)

    _send_email(patient['email'], subject, body, attachments=attachments)
    # SMS (optional)
    try:
        if patient.get('phone'):
            _send_sms(patient['phone'], f"{clinic}: Appt {appointment['date']} {appointment['start_time']} with {appointment['doctor_name']} confirmed.")
    except Exception:
        pass

def schedule_reminders(patient: Dict, appointment: Dict) -> pd.DataFrame:
    """Create a reminders.csv with three reminders; sending is handled by a separate script or manual trigger."""
    import pandas as pd
    appt_dt = pd.to_datetime(f"{appointment['date']} {appointment['start_time']}")
    # 1st: 48h before (regular), 2nd: 24h before (ask forms), 3rd: 2h before (final confirm/reason)
    r1 = appt_dt - pd.Timedelta(hours=48)
    r2 = appt_dt - pd.Timedelta(hours=24)
    r3 = appt_dt - pd.Timedelta(hours=2)
    df = pd.DataFrame([
        {"type":"Reminder 1","when":r1.isoformat(),"email":patient['email'],"phone":patient['phone']},
        {"type":"Reminder 2","when":r2.isoformat(),"email":patient['email'],"phone":patient['phone']},
        {"type":"Reminder 3","when":r3.isoformat(),"email":patient['email'],"phone":patient['phone']},
    ])
    path = OUTPUTS / "reminders.csv"
    df.to_csv(path, index=False)
    return df
