import string
import unittest

from password_generator import DIGITS, LOWER, SYMBOLS, UPPER, generate_password
from password_strength import check_strength


class TestPasswordGenerator(unittest.TestCase):
    def test_default_length_and_all_sets_present(self):
        pw = generate_password()
        self.assertEqual(len(pw), 16)
        self.assertTrue(any(c in LOWER for c in pw))
        self.assertTrue(any(c in UPPER for c in pw))
        self.assertTrue(any(c in DIGITS for c in pw))
        self.assertTrue(any(c in SYMBOLS for c in pw))

    def test_only_letters_when_other_sets_disabled(self):
        pw = generate_password(30, digits=False, symbols=False)
        self.assertTrue(all(c in string.ascii_letters for c in pw))

    def test_invalid_arguments_raise(self):
        with self.assertRaises(ValueError):
            generate_password(16, upper=False, lower=False, digits=False, symbols=False)
        with self.assertRaises(ValueError):
            generate_password(2)


class TestPasswordStrength(unittest.TestCase):
    def test_common_password_is_weak(self):
        self.assertEqual(check_strength("password")[1], "Weak")

    def test_short_simple_password_is_weak(self):
        self.assertEqual(check_strength("abc")[1], "Weak")

    def test_long_mixed_password_is_strong(self):
        self.assertEqual(check_strength("Tr0ub4dor&3xyz!")[1], "Strong")


if __name__ == "__main__":
    unittest.main()
