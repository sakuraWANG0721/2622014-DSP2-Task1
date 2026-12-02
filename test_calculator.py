import math
import unittest

from calculator import CalculatorApp


class CalculatorTest(unittest.TestCase):
    def setUp(self):
        self.calc = CalculatorApp()

    def enter(self, *keys):
        for key in keys:
            self.calc.press(key)
        return self.calc.result.value

    def test_basic_operations(self):
        for keys, expected in [
            (("1", "2", "+", "3", "="), 15),
            (("9", "-", "2", "="), 7),
            (("6", "*", "7", "="), 42),
            (("8", "/", "2", "="), 4),
            ((".", "5", "+", ".", "5", "="), 1),
            (("2", "+", "3", "*", "4", "="), 20),
            (("2", "+", "*", "3", "="), 6),
        ]:
            self.enter("AC")
            self.assertAlmostEqual(float(self.enter(*keys)), expected)

    def test_scientific_functions(self):
        for keys, expected in [
            (("3", "0", "sin"), 0.5),
            (("6", "0", "cos"), 0.5),
            (("4", "5", "tan"), 1),
            (("1", "0", "0", "log"), 2),
            (("1", "ln"), 0),
            (("9", "√"), 3),
            (("5", "x²"), 25),
            (("2", "10ˣ"), 100),
            (("π",), math.pi),
            (("2", "+", "9", "√", "*", "4", "="), 20),
            (("2", "+", "3", "x²", "="), 11),
        ]:
            self.enter("AC")
            self.assertAlmostEqual(float(self.enter(*keys)), expected)

    def test_invalid_inputs_and_recovery(self):
        for keys in [
            ("1", "/", "0", "="), ("0", "log"),
            ("1", "+/-", "ln"), ("1", "+/-", "√"),
            ("9", "0", "tan"), ("1", "0", "0", "0", "10ˣ"),
        ]:
            self.enter("AC")
            self.assertEqual(self.enter(*keys), "Error")
            self.assertEqual(self.enter("7"), "7")
        self.assertEqual(self.enter("AC", ".", ".", "5"), "0.5")
        self.assertEqual(self.enter("AC", "5", "0", "%"), "0.5")
        self.assertEqual(self.enter("AC", "4", "+/-", "+/-"), "4")
        self.assertEqual(self.enter("AC", "1", ".", "+/-", "5"), "-1.5")
        self.assertEqual(self.enter("AC", "0", ".", "+/-", "5"), "-0.5")
        self.assertEqual(self.enter("AC", "+/-"), "0")
        self.assertEqual(self.enter("AC", "5", "0", "%", "5"), "5")


if __name__ == "__main__":
    unittest.main()
