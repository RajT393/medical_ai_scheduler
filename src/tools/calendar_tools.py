from __future__ import annotations
from dataclasses import dataclass
from pathlib import Path
import pandas as pd
from typing import List, Dict, Optional
import datetime as dt
import pytz

BASE = Path(__file__).resolve().parents[2]
DATA = BASE / "data"
SCHEDULE_XLSX = DATA / "doctors_schedule.xlsx"

IST = pytz.timezone("Asia/Kolkata")

@dataclass
class Slot:
    date: str
    doctor_id: str
    doctor_name: str
    location: str
    start_time: str
    end_time: str
    status: str
    patient_id: str
    notes: str

def _load_schedule() -> pd.DataFrame:
    return pd.read_excel(SCHEDULE_XLSX, sheet_name="Schedule", dtype=str).fillna("")

def _save_schedule(df: pd.DataFrame):
    with pd.ExcelWriter(SCHEDULE_XLSX, engine="openpyxl") as writer:
        df.to_excel(writer, index=False, sheet_name="Schedule")

def _compute_end(start_time: str, minutes: int) -> str:
    h, m = map(int, start_time.split(":"))
    t = dt.datetime(2000, 1, 1, h, m) + dt.timedelta(minutes=minutes)
    return t.strftime("%H:%M")

def get_available_slots(doctor_id: Optional[str]=None, date: Optional[str]=None, location: Optional[str]=None) -> List[Dict]:
    df = _load_schedule()
    mask = df['status'].eq("Available")
    if doctor_id:
        mask &= df['doctor_id'].eq(doctor_id)
    if date:
        mask &= df['date'].eq(date)
    if location:
        mask &= df['location'].str.contains(location, case=False, na=False)
    return df[mask].to_dict(orient="records")

def book_slot(patient_id: str, doctor_id: str, date: str, start_time: str, duration_min: int) -> Dict:
    df = _load_schedule()
    mask = (df['doctor_id'].eq(doctor_id) & df['date'].eq(date) & df['start_time'].eq(start_time))
    if not mask.any():
        raise ValueError("Requested slot not found")
    idx = df.index[mask][0]
    if df.at[idx, 'status'] != "Available":
        raise ValueError("Slot already booked")
    df.at[idx, 'status'] = "Booked"
    df.at[idx, 'patient_id'] = patient_id
    df.at[idx, 'end_time'] = _compute_end(df.at[idx, 'start_time'], duration_min)
    _save_schedule(df)
    return df.loc[idx].to_dict()

def generate_ics(appointment: Dict) -> str:
    """Generate ICS content for the appointment."""
    from ics import Calendar, Event
    from datetime import datetime
    tz = IST
    date = appointment['date']
    start = appointment['start_time']
    end = appointment['end_time']
    start_dt = tz.localize(datetime.strptime(f"{date} {start}", "%Y-%m-%d %H:%M"))
    end_dt = tz.localize(datetime.strptime(f"{date} {end}", "%Y-%m-%d %H:%M"))
    c = Calendar()
    e = Event()
    e.name = f"Clinic Appointment with {appointment['doctor_name']}"
    e.begin = start_dt
    e.end = end_dt
    e.location = appointment.get('location', 'Clinic')
    e.description = f"Patient ID: {appointment.get('patient_id','')}"
    c.events.add(e)
    return str(c)
