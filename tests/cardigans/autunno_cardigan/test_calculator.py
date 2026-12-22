import unittest
from cardigans.autunno_cardigan.calculator import calculate

EXAMPLE = dict(
    swatch_width=10, swatch_height=8.5, shoulders=96, chest=0,
    body_ease=6, cardigan_length=48, arm=24, sleeve_ease=16,
    sleeve_length=50, sleeve_adjust=0, neck=33, neck_ease=8,
    decrease_rows=15,
)

class TestCalculator(unittest.TestCase):
    def test_designer_example(self):
        result = calculate(EXAMPLE)
        self.assertEqual(result['back']['foundation_chains'], '90 + 2')
        self.assertEqual(result['front_each']['foundation_chains'], '42 + 2')
        self.assertEqual(result['sleeve_each']['foundation_chains'], '72 + 2')
        self.assertEqual(result['back']['rows'], 45)
        self.assertAlmostEqual(result['back']['raw_rows'], 39 * 10 / 8.5)
        self.assertAlmostEqual(result['back']['raw_stitches'], 51 * 18 / 10)
        self.assertEqual(result['sleeve_each']['rows'], 60)
        self.assertEqual(result['neckline']['end_clusters'], 4)
        self.assertEqual(sum(result['neckline']['per_row']), 18)

    def test_row_gauge_changes_results(self):
        self.assertEqual(calculate(dict(EXAMPLE, swatch_height=10))['back']['rows'], 40)

    def test_chest_override(self):
        self.assertEqual(calculate(dict(EXAMPLE, chest=110))['measurements']['reference'], 'chest')

    def test_invalid_rows(self):
        with self.assertRaises(ValueError):
            calculate(dict(EXAMPLE, decrease_rows=2.5))

if __name__ == '__main__':
    unittest.main()