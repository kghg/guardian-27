"""Authenticated local regression checks for Claude F10 nonce-budget concern."""
import unittest
from unittest.mock import patch
from secure_ipc import Channel, NONCE_BUDGET

class ReplayBudgetTests(unittest.TestCase):
    def test_no_eviction_of_replayable_nonces_at_budget(self):
        clock=[1_700_000_000.0,1000.0]
        with patch("secure_ipc.time.time",side_effect=lambda:clock[0]), patch("secure_ipc.time.monotonic",side_effect=lambda:clock[1]):
            c=Channel("fixture-only-secret-01234567890123456789")
            first=c.pack("/health")
            c.unpack(first)
            for _ in range(NONCE_BUDGET-1):c.unpack(c.pack("/health"))
            self.assertEqual(len(c.seen),NONCE_BUDGET)
            with self.assertRaises(ValueError):c.unpack(first)
            with self.assertRaises(ValueError):c.unpack(c.pack("/health"))
            self.assertEqual(len(c.seen),NONCE_BUDGET)
            clock[0]+=126;clock[1]+=126
            c.unpack(c.pack("/health"))
            self.assertEqual(len(c.seen),1)
            with self.assertRaises(ValueError):c.unpack(first)

    def test_wall_rollback_does_not_reset_replay_state(self):
        clock=[1_700_000_000.0,1000.0]
        with patch("secure_ipc.time.time",side_effect=lambda:clock[0]), patch("secure_ipc.time.monotonic",side_effect=lambda:clock[1]):
            c=Channel("fixture-only-secret-01234567890123456789")
            packet=c.pack("/health");c.unpack(packet)
            clock[0]-=10;clock[1]+=1
            with self.assertRaises(ValueError):c.unpack(c.pack("/health"))
            self.assertEqual(len(c.seen),1)
            clock[0]+=11;clock[1]+=1
            with self.assertRaises(ValueError):c.unpack(packet)
            c.unpack(c.pack("/health"))
