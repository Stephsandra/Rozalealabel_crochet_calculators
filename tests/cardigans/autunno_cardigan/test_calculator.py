import unittest
from calculator import calculate

BASE = dict(swatch_width=10, swatch_height=10, shoulders=96, chest=0, body_ease=6,
            cardigan_length=48, arm=24, sleeve_ease=16, sleeve_length=50,
            sleeve_adjust=0, neck=33, neck_ease=8, decrease_rows=15, body_stretch_pct=14.5)

class CalculatorTests(unittest.TestCase):
    def test_example(self):
        result = calculate(BASE)
        self.assertEqual(result['back']['foundation_chains'], 92)
        self.assertEqual(result['front_each']['foundation_chains'], 44)
        self.assertEqual(result['sleeve_each']['foundation_chains'], 74)
        self.assertEqual(result['neckline']['end_clusters'], 4)
        self.assertEqual(sum(result['neckline']['per_row']), 18)
        self.assertEqual(result['back']['rows'], 50)
        self.assertEqual(result['sleeve_each']['rows'], 75)
    def test_zero_stretch(self):
        self.assertEqual(calculate(dict(BASE, body_stretch_pct=0))['back']['rows'], 60)
    def test_bad_stretch(self):
        with self.assertRaises(ValueError): calculate(dict(BASE, body_stretch_pct=100))
    def test_chest_override(self):
        d = dict(BASE, chest=110)
        self.assertEqual(calculate(d)['measurements']['reference'], 'chest')
    def test_invalid(self):
        with self.assertRaises(ValueError): calculate(dict(BASE, swatch_width=0))

if __name__ == '__main__': unittest.main()
