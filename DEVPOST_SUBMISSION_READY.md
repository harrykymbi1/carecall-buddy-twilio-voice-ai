# Devpost Copy-Paste Submission — Twilio Voice AI Hackathon ($30,000)

- **Project Name**: CareCall Buddy
- **Elevator Pitch**: A gentle, low-latency Twilio ConversationRelay Voice AI companion that conducts 90-second daily medication & wellness calls with seniors living alone, handles mid-sentence barge-in naturally, and escalates urgent symptom alerts to family caregivers.
- **Built With**: `python`, `twilio`, `conversation-relay`, `websockets`, `elevenlabs`, `html5`, `voice-ai`
- **Inspiration**: Millions of seniors live alone where app-based check-ins fail due to tiny screens, while traditional rigid IVR phone trees frustrate elders when they speak mid-prompt.
- **What it does**: Places daily PSTN phone calls (no smartphone app required for the senior), uses Twilio `<ConversationRelay interruptible="true" dtmfDetection="true">` to stream empathetic voice turns, yields immediately upon mid-sentence interruption, supports keypad `1`/`9` fallback for hearing/speech accessibility, and logs structured adherence + red-flag symptom alerts (`dizziness`, `falls`, `chest pain`) to a live family console.
- **How we built it**: Built a zero-dependency Python ConversationRelay engine (`carecall_engine.py`), TwiML webhook server (`server.py`), live caregiver console (`static/dashboard.html`), and automated barge-in/escalation unit tests (`test_carecall.py`).
