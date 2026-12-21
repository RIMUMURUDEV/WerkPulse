import unittest
from analyse import auswertung, simulation


class Schichttests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.daten = auswertung()

    def test_schichten(self):
        df = simulation()
        self.assertEqual(len(df), 540)
        self.assertFalse(df.duplicated(['Tag', 'Anlage']).any())
        self.assertTrue(((df.Minuten == 0) == (df.Grund == 'Kein Stopp')).all())

    def test_zeitliche_trennung(self):
        self.assertEqual(self.daten.groupby('Tag').size().to_dict(),
                         {tag: 3 for tag in range(121, 181)})

    def test_risiko(self):
        self.assertTrue(self.daten.Risiko.between(0, 1).all())

    def test_warnschwellen(self):
        defekt = self.daten.Ausfall.astype(bool)
        for grenze, erwartet in [(0.1, (10, 34, 3)), (0.2, (5, 11, 8))]:
            with self.subTest(grenze=grenze):
                alarm = self.daten.Risiko >= grenze
                self.assertEqual(((alarm & defekt).sum(), (alarm & ~defekt).sum(),
                                  (~alarm & defekt).sum()), erwartet)

    def test_stillstand(self):
        self.assertEqual(self.daten.groupby('Grund').Minuten.sum().to_dict(),
                         {'Technik': 1069, 'Umrüstung': 736, 'Material': 437, 'Kein Stopp': 0})
