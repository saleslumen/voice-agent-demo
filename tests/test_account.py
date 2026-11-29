import unittest

import account


class AccountTest(unittest.TestCase):
    def test_find_known_number(self):
        self.assertEqual(account.find("5550102000"), "Jordan")

    def test_find_unknown_number(self):
        self.assertIsNone(account.find("0000000000"))


if __name__ == "__main__":
    unittest.main()