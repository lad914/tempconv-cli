import io
import json
import unittest

import tempconv


class JsonOutputTests(unittest.TestCase):
    def convert(self, argv):
        stream = io.StringIO()
        status = tempconv.run(argv, stream=stream)
        return status, stream.getvalue()

    def test_precision_is_applied(self):
        status, out = self.convert(["21.457C", "--to", "F", "--json", "--precision", "1"])
        self.assertEqual(status, 0)
        self.assertEqual(json.loads(out)["value"], 70.6)

    def test_each_input_gets_a_line(self):
        status, out = self.convert(["0C", "100C", "--to", "F", "--json"])
        self.assertEqual(status, 0)
        self.assertEqual(len(out.strip().splitlines()), 2)

    def test_input_is_echoed(self):
        status, out = self.convert([" 300K ", "--to", "C", "--json"])
        self.assertEqual(status, 0)
        self.assertEqual(json.loads(out)["input"], "300K")


if __name__ == "__main__":
    unittest.main()
