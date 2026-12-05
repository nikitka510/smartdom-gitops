import unittest

import app


class RulesTest(unittest.TestCase):
    def test_overheat_only(self) -> None:
        self.assertEqual(app.evaluate_rules(31.0, False, 28.0), ["overheat"])

    def test_intrusion_only(self) -> None:
        self.assertEqual(app.evaluate_rules(20.0, True, 28.0), ["intrusion"])

    def test_both_alerts(self) -> None:
        self.assertEqual(app.evaluate_rules(30.0, True, 28.0), ["overheat", "intrusion"])

    def test_ok(self) -> None:
        self.assertEqual(app.evaluate_rules(20.0, False, 28.0), [])
        self.assertEqual(app.evaluate_rules(None, False, 28.0), [])


if __name__ == "__main__":
    unittest.main()
