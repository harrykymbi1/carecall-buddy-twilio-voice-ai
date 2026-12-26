# -*- coding: utf-8 -*-
"""
CareCall Buddy — Low-Latency Twilio ConversationRelay Voice AI Engine
Handles bidirectional voice turns, graceful mid-sentence interruption (barge-in),
DTMF fallback, medication adherence extraction, and caregiver red-flag alerts.
"""
from dataclasses import dataclass, field
from typing import Dict, List, Optional
import re
import time


RED_FLAG_PATTERNS = [
    r"\b(dizzy|dizziness|chest pain|fell|fall|fallen|short of breath|faint|emergency|help me)\b",
    r"(어지러|가슴이?\s*아파|넘어졌|숨이?\s*차|응급|도와줘)",
]

MED_TAKEN_PATTERNS = [
    r"\b(took|taken|already had|yes i did|just swallowed|finished my pills)\b",
    r"(먹었어|복용했|방금\s*먹었|약\s*챙겼)",
]

MED_MISSED_PATTERNS = [
    r"\b(forgot|not yet|haven't|skipped|ran out)\b",
    r"(깜빡|아직\s*안|못\s*먹었|약이\s*떨어졌)",
]


@dataclass
class CallSession:
    call_sid: str
    elder_name: str = "Mrs. Park"
    language: str = "en-US"
    med_status: str = "unknown"  # unknown | taken | missed
    wellness_status: str = "normal"  # normal | alert
    interruption_count: int = 0
    turns: List[Dict[str, str]] = field(default_factory=list)
    alerts: List[str] = field(default_factory=list)
    created_at: float = field(default_factory=time.time)


class CareCallRelayEngine:
    def __init__(self):
        self.sessions: Dict[str, CallSession] = {}

    def build_twiml(self, ws_url: str, elder_name: str = "Mrs. Park", lang: str = "en-US") -> str:
        greeting = (
            f"Good morning {elder_name}! This is CareCall Buddy checking in. "
            "Did you have a chance to take your morning blood pressure medication, and how are you feeling today?"
        )
        return (
            '<?xml version="1.0" encoding="UTF-8"?>\n'
            "<Response>\n"
            "  <Connect>\n"
            f'    <ConversationRelay url="{ws_url}" welcomeGreeting="{greeting}" '
            f'language="{lang}" ttsProvider="ElevenLabs" interruptible="true" dtmfDetection="true" />\n'
            "  </Connect>\n"
            "</Response>"
        )

    def handle_relay_frame(self, frame: dict) -> Optional[dict]:
        ftype = frame.get("type")
        call_sid = frame.get("callSid", "CA_DEMO_001")
        session = self.sessions.setdefault(call_sid, CallSession(call_sid=call_sid))

        if ftype == "setup":
            custom = frame.get("customParameters") or {}
            session.elder_name = custom.get("elderName", session.elder_name)
            session.language = custom.get("lang", session.language)
            return {
                "type": "metadata",
                "callSid": call_sid,
                "status": "session_initialized",
                "elderName": session.elder_name,
            }

        if ftype == "interrupt":
            session.interruption_count += 1
            uttered_until = frame.get("utteranceUntilInterrupt", "")
            session.turns.append({"role": "system_barge_in", "text": f"Interrupted after: {uttered_until}"})
            return {
                "type": "text",
                "token": "Oh, go right ahead—I am listening.",
                "last": True,
            }

        if ftype == "dtmf":
            digit = str(frame.get("digit", ""))
            if digit == "1":
                session.med_status = "taken"
                return {"type": "text", "token": "Wonderful, I logged that you took your morning medication. Have a peaceful day!", "last": True}
            if digit == "9":
                session.wellness_status = "alert"
                alert_msg = f"URGENT DTMF-9 SOS triggered by {session.elder_name} ({call_sid})"
                session.alerts.append(alert_msg)
                return {"type": "text", "token": "I have notified your family caregiver right now. Please stay seated and safe—they are calling you immediately.", "last": True}
            return {"type": "text", "token": "Press 1 if you took your medication, or press 9 if you would like your family to call you right away.", "last": True}

        if ftype == "prompt":
            user_text = (frame.get("voicePrompt") or "").strip()
            session.turns.append({"role": "elder", "text": user_text})
            reply = self._generate_clinical_checkin_reply(session, user_text)
            session.turns.append({"role": "agent", "text": reply})
            return {"type": "text", "token": reply, "last": True}

        return None

    def _generate_clinical_checkin_reply(self, session: CallSession, text: str) -> str:
        low = text.lower()
        for pat in RED_FLAG_PATTERNS:
            if re.search(pat, low, flags=re.I):
                session.wellness_status = "alert"
                alert = f"SYMPTOM ALERT [{session.elder_name}]: '{text}'"
                session.alerts.append(alert)
                return (
                    f"I hear that you are experiencing discomfort, {session.elder_name}. "
                    "Please sit down comfortably right now. I have just sent an urgent alert to your daughter's phone so she can check on you immediately."
                )

        for pat in MED_TAKEN_PATTERNS:
            if re.search(pat, low, flags=re.I):
                session.med_status = "taken"
                return (
                    f"That is great news, {session.elder_name}! I checked off your morning medication with a glass of water. "
                    "Are you feeling steady and rested today?"
                )

        for pat in MED_MISSED_PATTERNS:
            if re.search(pat, low, flags=re.I):
                session.med_status = "missed"
                return (
                    f"No worries at all, {session.elder_name}. Your pill box is right by the kitchen kettle—would you like me to stay on the line for thirty seconds while you take it with water?"
                )

        return (
            f"Thank you for sharing that, {session.elder_name}. Just so I update your family wellness log accurately, "
            "did you already take your morning pill today, or press 1 for yes?"
        )

    def summary_snapshot(self) -> List[dict]:
        return [
            {
                "callSid": s.call_sid,
                "elderName": s.elder_name,
                "medStatus": s.med_status,
                "wellnessStatus": s.wellness_status,
                "interruptionsHandled": s.interruption_count,
                "alerts": s.alerts,
                "turnCount": len(s.turns),
                "turns": s.turns[-6:],
            }
            for s in self.sessions.values()
        ]
