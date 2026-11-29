import unittest

import passcode


class PasscodeTest(unittest.TestCase):
    def test_digits_from_words(self):
        self.assertEqual(passcode.digits("one two three"), ("1", "2", "3"))

    def test_accepts_code(self):
        self.assertTrue(passcode.accepts("one two three"))

    def test_attempt_requires_spoken_and_argument(self):
        self.assertTrue(passcode.attempt("123", "one two three"))


if __name__ == "__main__":
    unittest.main()