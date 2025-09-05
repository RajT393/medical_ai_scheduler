from __future__ import annotations
import pandas as pd
from pathlib import Path
from typing import Optional, Dict

BASE = Path(__file__).resolve().parents[2]
DATA = BASE / "data"
PATIENTS_CSV = DATA / "patients.csv"

class PatientDB:
    def __init__(self, csv_path: Path = PATIENTS_CSV):
        self.csv_path = Path(csv_path)
        self.df = pd.read_csv(self.csv_path, dtype=str).fillna("")

    def save(self):
        self.df.to_csv(self.csv_path, index=False)

    def lookup(self, first_name: str, last_name: str, dob: str) -> Optional[Dict]:
        mask = (
            (self.df['first_name'].str.lower() == first_name.lower().strip()) &
            (self.df['last_name'].str.lower() == last_name.lower().strip()) &
            (self.df['dob'] == dob.strip())
        )
        if mask.any():
            rec = self.df.loc[mask].iloc[0].to_dict()
            return rec
        return None

    def add_patient(self, record: Dict) -> Dict:
        # Assign new patient_id
        next_id = f"P{len(self.df) + 1:03d}"
        record = {**record}
        record.setdefault("patient_id", next_id)
        record.setdefault("returning", "no")
        for col in self.df.columns:
            record.setdefault(col, "")
        self.df = pd.concat([self.df, pd.DataFrame([record])[self.df.columns]], ignore_index=True)
        self.save()
        return record

    def upsert_patient(self, record: Dict) -> Dict:
        # Upsert by patient_id
        pid = record.get("patient_id")
        if pid and (self.df['patient_id'] == pid).any():
            idx = self.df.index[self.df['patient_id'] == pid][0]
            for k,v in record.items():
                if k in self.df.columns:
                    self.df.at[idx, k] = v
            self.save()
            return self.df.loc[idx].to_dict()
        else:
            return self.add_patient(record)
