import re
import dateparser

class SchedulingAgent:
    def __init__(self):
        self.reset()

    def reset(self):
        self.state = {
            "first_name": None,
            "last_name": None,
            "dob": None,
            "doctor": None,
            "location": None,
            "reason": None,
            "email": None,
            "phone": None,
            "insurance": None,
            "member_id": None,
            "group": None,
            "slot": None,
        }

    def parse_message(self, message: str):
        """Extract entities from user input in any order (fuzzy parsing)."""
        msg = message.lower()

        # Name extraction
        if not self.state["first_name"]:
            match = re.search(r"\bmy name is ([a-z]+)", msg)
            if match:
                self.state["first_name"] = match.group(1).title()
        if not self.state["last_name"]:
            match = re.search(r"last name is ([a-z]+)", msg)
            if match:
                self.state["last_name"] = match.group(1).title()

        # DOB extraction
        if not self.state["dob"]:
            date = dateparser.parse(message, settings={"DATE_ORDER": "DMY"})
            if date:
                self.state["dob"] = date.strftime("%d-%m-%Y")

        # Doctor + Location
        if not self.state["doctor"]:
            match = re.search(r"dr\.?\s*([a-z]+)", msg)
            if match:
                self.state["doctor"] = "Dr " + match.group(1).title()
        if not self.state["location"]:
            match = re.search(r"(bengaluru|mumbai|delhi|hyderabad|chennai)", msg)
            if match:
                self.state["location"] = match.group(1).title()

        # Reason
        if not self.state["reason"]:
            match = re.search(r"(fever|cough|cold|headache|checkup|pain)", msg)
            if match:
                self.state["reason"] = match.group(1)

        # Email + Phone
        if not self.state["email"]:
            match = re.search(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-z]{2,}", msg)
            if match:
                self.state["email"] = match.group(0)
        if not self.state["phone"]:
            match = re.search(r"\+?\d{10,13}", msg)
            if match:
                self.state["phone"] = match.group(0)

        # Insurance
        if not self.state["insurance"]:
            match = re.search(r"insurance\s+([a-z]+)", msg)
            if match:
                self.state["insurance"] = match.group(1).title()
        if not self.state["member_id"]:
            match = re.search(r"member\s+([a-z0-9]+)", msg)
            if match:
                self.state["member_id"] = match.group(1).upper()
        if not self.state["group"]:
            match = re.search(r"group\s+([a-z0-9]+)", msg)
            if match:
                self.state["group"] = match.group(1).upper()

        # Slot
        if not self.state["slot"]:
            match = re.search(r"\b(10 ?am|11 ?am|2 ?pm|3 ?pm)\b", msg)
            if match:
                self.state["slot"] = match.group(1)

    def get_missing_fields(self):
        return [k for k, v in self.state.items() if v is None]

    def generate_reply(self, message: str):
        """Process user message and return polite assistant response."""
        self.parse_message(message)
        missing = self.get_missing_fields()

        if not missing:
            return (
                f"✅ Great! I have all your details:\n\n"
                f"👤 {self.state['first_name']} {self.state['last_name']} ({self.state['dob']})\n"
                f"🩺 {self.state['doctor']} at {self.state['location']}\n"
                f"📧 {self.state['email']} | 📱 {self.state['phone']}\n"
                f"💳 Insurance: {self.state['insurance']} ({self.state['member_id']}, {self.state['group']})\n"
                f"Reason: {self.state['reason']}\n"
                f"⏰ Preferred slot: {self.state['slot']}\n\n"
                f"I’ll now confirm and book this appointment for you. 🙌"
            )
        else:
            friendly = {
                "first_name": "your first name",
                "last_name": "your last name",
                "dob": "your date of birth",
                "doctor": "the doctor’s name",
                "location": "clinic location",
                "reason": "reason for visit",
                "email": "your email",
                "phone": "your phone number",
                "insurance": "insurance carrier",
                "member_id": "insurance member ID",
                "group": "insurance group",
                "slot": "preferred time slot",
            }
            need = [friendly[f] for f in missing]
            return f"👍 Got it. Could you also share {', '.join(need)}?"

