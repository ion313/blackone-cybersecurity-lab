import unittest
from src.audit import audit, REQUIRED

class AuditTests(unittest.TestCase):
    def test_good_config(self):
        self.assertEqual(audit(REQUIRED.copy()), [])
    def test_bad_config(self):
        self.assertEqual(len(audit({**REQUIRED, "debug": True})), 1)
    def test_missing_fields(self):
        self.assertEqual(len(audit({})), len(REQUIRED))
    def test_wrong_type(self):
        with self.assertRaises(ValueError):
            audit([])

if __name__ == "__main__":
    unittest.main()
