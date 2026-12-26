# CareCall Buddy — Twilio Voice AI Hackathon ($30,000)

Low-latency daily wellness & medication check-in Voice AI companion for older adults living alone, powered by **Twilio Voice `<ConversationRelay>`**, graceful mid-sentence barge-in handling, DTMF keypad accessibility fallback (`1` = medication taken, `9` = caregiver SOS), and real-time red-flag symptom escalation.

## Quick Start
```bash
python test_carecall.py
python server.py
# Open http://127.0.0.1:8080 for the interactive ConversationRelay & Caregiver Console
# Point Twilio Voice Webhook to POST /twiml/outbound-checkin
```
