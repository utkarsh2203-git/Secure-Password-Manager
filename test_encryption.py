import unittest

from cryptography.fernet import InvalidToken

from encryption import Vault, generate_salt


class TestVault(unittest.TestCase):
    def setUp(self):
        self.salt = generate_salt()

    def test_round_trip(self):
        vault = Vault("correct horse battery", self.salt)
        token = vault.encrypt("Instagram123")
        self.assertNotIn("Instagram123", token)
        self.assertEqual(vault.decrypt(token), "Instagram123")

    def test_wrong_master_password_fails(self):
        token = Vault("correct horse battery", self.salt).encrypt("secret")
        with self.assertRaises(InvalidToken):
            Vault("wrong password", self.salt).decrypt(token)

    def test_same_password_different_salt_gives_different_ciphertext_keys(self):
        token = Vault("master-pass-1", self.salt).encrypt("x")
        with self.assertRaises(InvalidToken):
            Vault("master-pass-1", generate_salt()).decrypt(token)

    def test_tampered_token_fails(self):
        vault = Vault("master-pass-1", self.salt)
        token = vault.encrypt("secret")
        tampered = token[:-2] + ("AA" if token[-2:] != "AA" else "BB")
        with self.assertRaises(InvalidToken):
            vault.decrypt(tampered)


if __name__ == "__main__":
    unittest.main()
