from pathlib import Path
from src.tools.database_tools import PatientDB
from src.tools.calendar_tools import get_available_slots, book_slot

def test_patient_lookup_and_add():
    db = PatientDB()
    rec = db.lookup("Aarav","Sharma","1990-01-01")
    assert rec is None or isinstance(rec, dict)
    # add
    new = db.add_patient({"first_name":"Unit","last_name":"Test","dob":"1999-09-09","email":"u@test.com","phone":"+911234567890"})
    assert new["patient_id"].startswith("P")

def test_schedule_fetch_and_booking(tmp_path):
    slots = get_available_slots()
    assert isinstance(slots, list)
    if slots:
        s = slots[0]
        booked = book_slot("P999", s["doctor_id"], s["date"], s["start_time"], 30)
        assert booked["status"] == "Booked"
