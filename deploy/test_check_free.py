import unittest
from check_free import problems

A1 = lambda o, g: {"display-name": "a", "shape": "VM.Standard.A1.Flex", "shape-config": {"ocpus": o, "memory-in-gbs": g}}

class T(unittest.TestCase):
    def test_free(self):
        self.assertEqual(problems([A1(4, 24)], 100, 0), [])

    def test_not_free(self):
        self.assertEqual(len(problems([A1(4, 24), A1(1, 6)], 100, 0)), 1)
        self.assertEqual(len(problems([{"display-name": "b", "shape": "VM.Standard.E4.Flex"}], 50, 0)), 1)
        self.assertEqual(len(problems([], 150, 100)), 1)

if __name__ == "__main__":
    unittest.main()
