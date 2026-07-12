import io
import json
import unittest

import tempconv


class ParseTests(unittest.TestCase):
    def test_reads_integer_celsius(self):
        self.assertEqual(tempconv.parse_temperature("21C"), (21.0, "C"))

    def test_reads_spaced_fahrenheit(self):
        self.assertEqual(tempconv.parse_temperature(" 98.6 F "), (98.6, "F"))

    def test_accepts_long_unit_names(self):
        self.assertEqual(tempconv.parse_temperature("-5 kelvin"), (-5.0, "K"))

    def test_rejects_missing_unit(self):
        with self.assertRaises(tempconv.ConversionError):
            tempconv.parse_temperature("21")

    def test_rejects_unknown_unit(self):
        with self.assertRaises(tempconv.ConversionError):
            tempconv.parse_temperature("21R")


class ConversionTests(unittest.TestCase):
    def test_freezing_point(self):
        self.assertAlmostEqual(tempconv.convert(0, "C", "F"), 32.0)

    def test_boiling_point(self):
        self.assertAlmostEqual(tempconv.convert(100, "C", "K"), 373.15)

    def test_round_trip(self):
        for value in (-40.0, 0.0, 37.5, 212.0):
            fahrenheit = tempconv.convert(value, "C", "F")
            self.assertAlmostEqual(tempconv.convert(fahrenheit, "F", "C"), value)

    def test_below_absolute_zero_is_rejected(self):
        with self.assertRaises(tempconv.ConversionError):
            tempconv.convert(-500, "C", "K")


class FormatTests(unittest.TestCase):
    def test_trims_trailing_zeros(self):
        self.assertEqual(tempconv.format_value(21.5, 2), "21.5")

    def test_keeps_whole_numbers(self):
        self.assertEqual(tempconv.format_value(100.0, 2), "100")

    def test_respects_precision(self):
        self.assertEqual(tempconv.format_value(21.555, 1), "21.6")

    def test_rejects_negative_precision(self):
        with self.assertRaises(tempconv.ConversionError):
            tempconv.format_value(1.0, -1)


class CliTests(unittest.TestCase):
    def run_cli(self, argv):
        stream = io.StringIO()
        status = tempconv.run(argv, stream=stream)
        return status, stream.getvalue()

    def test_converts_single_value(self):
        status, out = self.run_cli(["21C", "--to", "F"])
        self.assertEqual(status, 0)
        self.assertEqual(out.strip(), "69.8F")

    def test_converts_several_values(self):
        status, out = self.run_cli(["0C", "100C", "--to", "K"])
        self.assertEqual(status, 0)
        self.assertEqual(out.split(), ["273.15K", "373.15K"])

    def test_json_output(self):
        status, out = self.run_cli(["100C", "--to", "F", "--json"])
        self.assertEqual(status, 0)
        self.assertEqual(json.loads(out)["unit"], "F")

    def test_bad_value_sets_exit_code(self):
        status, _ = self.run_cli(["nope"])
        self.assertEqual(status, 1)


if __name__ == "__main__":
    unittest.main()
