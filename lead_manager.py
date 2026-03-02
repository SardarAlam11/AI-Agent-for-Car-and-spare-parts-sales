"""
Lead Manager – Free Version
Saves leads and feedback to JSON files in the same folder as main.py
"""

import json, uuid, datetime
from pathlib import Path


def _load(path: Path) -> list:
    if path.exists():
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except Exception:
            return []
    return []


def _save(path: Path, data: list):
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")


class LeadManager:
    def __init__(self, data_dir: Path = None):
        if data_dir is None:
            data_dir = Path(__file__).parent
        self.leads_file    = data_dir / "leads.json"
        self.feedback_file = data_dir / "feedback.json"

    def save_lead(self, lead_data: dict) -> str:
        leads = _load(self.leads_file)
        lead_id = str(uuid.uuid4())[:8].upper()
        entry = {
            "id":         lead_id,
            "created_at": datetime.datetime.utcnow().isoformat(),
            "status":     "pending",
            **{k: v for k, v in lead_data.items() if k != "step"},
        }
        leads.append(entry)
        _save(self.leads_file, leads)
        print(f"  ✅ New lead saved: {lead_id} – {entry.get('name','?')} – {entry.get('car_model','?')}")
        return lead_id

    def get_all_leads(self) -> list:
        return _load(self.leads_file)

    def update_lead_status(self, lead_id: str, status: str):
        leads = _load(self.leads_file)
        for lead in leads:
            if lead.get("id") == lead_id:
                lead["status"] = status
                lead["updated_at"] = datetime.datetime.utcnow().isoformat()
        _save(self.leads_file, leads)

    def save_feedback(self, feedback: dict) -> None:
        items = _load(self.feedback_file)
        items.append({
            "created_at": datetime.datetime.utcnow().isoformat(),
            **feedback,
        })
        _save(self.feedback_file, items)

    def get_stats(self) -> dict:
        leads    = _load(self.leads_file)
        feedback = _load(self.feedback_file)
        ratings  = [f["rating"] for f in feedback if "rating" in f]
        return {
            "total_leads":    len(leads),
            "pending":        sum(1 for l in leads if l.get("status") == "pending"),
            "confirmed":      sum(1 for l in leads if l.get("status") == "confirmed"),
            "avg_rating":     round(sum(ratings) / len(ratings), 1) if ratings else 0,
            "total_feedback": len(feedback),
        }
