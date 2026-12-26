# -*- coding: utf-8 -*-
import unittest
from carecall_engine import CareCallRelayEngine


class CareCallEngineTests(unittest.TestCase):
    def test_twiml_contains_conversation_relay_and_interruptible(self):
        eng = CareCallRelayEngine()
        xml = eng.build_twiml("wss://demo.example.com/ws/relay", elder_name="Mrs. Park")
        self.assertIn("<ConversationRelay", xml)
        self.assertIn('interruptible="true"', xml)
        self.assertIn('dtmfDetection="true"', xml)

    def test_barge_in_interruption_and_red_flag_escalation(self):
        eng = CareCallRelayEngine()
        eng.handle_relay_frame({"type": "setup", "callSid": "CA_TEST_1", "customParameters": {"elderName": "Mrs. Lee"}})
        barge = eng.handle_relay_frame({"type": "interrupt", "callSid": "CA_TEST_1", "utteranceUntilInterrupt": "Good morning"})
        self.assertEqual(barge["type"], "text")
        self.assertTrue(barge["last"])

        alert_turn = eng.handle_relay_frame({"type": "prompt", "callSid": "CA_TEST_1", "voicePrompt": "I feel dizzy and fell near the sofa"})
        self.assertIn("urgent alert", alert_turn["token"].lower())
        snap = eng.summary_snapshot()[0]
        self.assertEqual(snap["wellnessStatus"], "alert")
        self.assertEqual(snap["interruptionsHandled"], 1)

    def test_medication_confirmation_and_dtmf(self):
        eng = CareCallRelayEngine()
        eng.handle_relay_frame({"type": "dtmf", "callSid": "CA_TEST_2", "digit": "1"})
        snap = eng.summary_snapshot()[0]
        self.assertEqual(snap["medStatus"], "taken")


if __name__ == "__main__":
    unittest.main()
