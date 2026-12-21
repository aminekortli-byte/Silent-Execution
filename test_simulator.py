import unittest
from pathlib import Path

from calculator import calculate
from simulator import Simulator

S = Path(__file__).parent / "scenarios"


class Tests(unittest.TestCase):
    def test_missing_category(self):
        report = Simulator.from_file(S / "scenario_missing.json").read_profile()
        self.assertEqual(report["cookies"], (0, "CATEGORY_ABSENT"))
        self.assertEqual(report["history"][1], "SUCCESS")

    def test_audit_f01(self):
        sim = Simulator.from_file(S / "scenario_audit_f01.json")
        self.assertEqual(sim.block("F01")["result"], "SUCCESS")
        self.assertEqual(sim.block("F01")["result"], "ALREADY_BLOCKED")
        self.assertEqual(sim.counters()["Bloqués (distincts)"], 1)
        self.assertEqual(sim.counters()["Tentatives de blocage"], 2)
        self.assertEqual(sim.restore("F01")["result"], "RESTORED")
        self.assertEqual(sim.counters()["Disponibles"], 1)

    def test_calculator(self):
        self.assertEqual(calculate("2+3*4"), "14")
        self.assertEqual(calculate("1/0"), "Erreur")

    def test_unknown_file_id(self):
        sim = Simulator.from_file(S / "scenario_standard.json")
        blocked = sim.block("UNKNOWN")
        self.assertEqual(blocked["result"], "FILE_NOT_FOUND")
        self.assertIsNone(blocked["previous_state"])
        self.assertIsNone(blocked["new_state"])
        self.assertEqual(sim.counters()["Tentatives de blocage"], 1)
        self.assertEqual(sim.counters()["Blocages effectifs"], 0)
        self.assertEqual(sim.counters()["Bloqués (distincts)"], 0)
        restored = sim.restore("UNKNOWN")
        self.assertEqual(restored["result"], "FILE_NOT_FOUND")
        self.assertIsNone(restored["previous_state"])
        self.assertIsNone(restored["new_state"])

    def test_restore_available_file(self):
        sim = Simulator.from_file(S / "scenario_standard.json")
        entry = sim.restore("F01")
        self.assertEqual(entry["result"], "ALREADY_AVAILABLE")
        self.assertEqual(entry["previous_state"], "disponible")
        self.assertEqual(entry["new_state"], "disponible")
        self.assertEqual(sim.counters()["Disponibles"], 3)
        self.assertEqual(sim.counters()["Bloqués (distincts)"], 0)

    def test_duplicate_ids(self):
        scenario = {"profile": {}, "files": [{"id": "F01"}, {"id": "F01"}]}
        with self.assertRaisesRegex(ValueError, "F01"):
            Simulator(scenario)


if __name__ == "__main__":
    unittest.main()
