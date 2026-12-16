import unittest
from pathlib import Path

from consult_orders import extract, grounding, reconcile
from consult_orders.extract import Item

DATA = Path(__file__).parent.parent / "data"


class ExtractTests(unittest.TestCase):
    def codes(self, text):
        return {i.code for i in extract.extract(text)[0]}

    def test_advised_test_is_found(self):
        self.assertEqual(self.codes("Doctor: CBC karwa lijiye."), {"LAB-CBC"})

    def test_negated_item_is_skipped(self):
        self.assertEqual(self.codes("Doctor: CBC karwa lo, X-ray ki zarurat nahi."), {"LAB-CBC"})

    def test_past_test_is_skipped(self):
        self.assertEqual(self.codes("Doctor: ECG pehle karwaya tha, normal tha."), set())

    def test_patient_lines_are_ignored(self):
        self.assertEqual(self.codes("Patient: Kya mujhe CBC karwa lena chahiye?"), set())

    def test_dose_and_frequency(self):
        item = extract.extract("Doctor: Metformin 500 mg continue rakhiye, 1-0-1.")[0][0]
        self.assertEqual((item.dose, item.frequency), ("500 mg", "1-0-1"))


class GroundingTests(unittest.TestCase):
    transcript = "Doctor: Dolo 650 le lijiye.\nPatient: Theek hai."

    def test_invented_item_is_rejected(self):
        fake = Item("medicine", "MED-AZI500", "Azithromycin 500", "Azithromycin le lijiye.", 0)
        grounded, rejected = grounding.check([fake], self.transcript)
        self.assertEqual(grounded, [])
        self.assertIn("not found", rejected[0][1])

    def test_quote_must_mention_item(self):
        wrong = Item("medicine", "MED-AZI500", "Azithromycin 500", "Dolo 650 le lijiye.", 0)
        self.assertEqual(grounding.check([wrong], self.transcript)[0], [])

    def test_real_item_is_kept(self):
        real = Item("medicine", "MED-PCM650", "Paracetamol 650", "dolo 650  le lijiye.", 1)
        self.assertEqual(len(grounding.check([real], self.transcript)[0]), 1)


class ReconcileTests(unittest.TestCase):
    def test_flags_unbilled_and_unadvised(self):
        text = (DATA / "consult_02.txt").read_text(encoding="utf-8")
        items, _ = extract.extract(text)
        rows = reconcile.reconcile(items, reconcile.load_billing(str(DATA / "billing.csv"), "V002"))
        status = {code: s for s, code, _, _ in rows}
        self.assertEqual(status["LAB-TSH"], "NOT BILLED")
        self.assertEqual(status["MED-AML5"], "NOT BILLED")
        self.assertEqual(status["LAB-KFT"], "NOT ADVISED")
        self.assertEqual(status["LAB-HBA1C"], "BILLED")


if __name__ == "__main__":
    unittest.main()
