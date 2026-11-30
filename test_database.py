import os
import tempfile
import unittest
from unittest import mock

import database
import backup


class TestDatabase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.patch = mock.patch.object(
            database, "DATABASE", os.path.join(self.tmp.name, "test.db")
        )
        self.patch.start()
        database.create_database()

    def tearDown(self):
        self.patch.stop()
        self.tmp.cleanup()

    def _make_user(self, name):
        self.assertTrue(database.register_user(name, f"{name}@x.com", "hash", "salt"))
        return database.get_user(name)["id"]

    def test_duplicate_user_rejected(self):
        self._make_user("alice")
        self.assertFalse(database.register_user("alice", "other@x.com", "h", "s"))

    def test_entry_crud(self):
        uid = self._make_user("alice")
        database.add_entry(uid, "github.com", "alice", "enc-pw", "enc-notes")

        rows = database.get_entries(uid)
        self.assertEqual(len(rows), 1)
        entry_id = rows[0]["id"]

        database.update_entry(uid, entry_id, "gitlab.com", "alice2", "enc2", "n2")
        row = database.get_entry(uid, entry_id)
        self.assertEqual(row["website"], "gitlab.com")

        database.delete_entry(uid, entry_id)
        self.assertEqual(database.get_entries(uid), [])

    def test_search_matches_website_and_username(self):
        uid = self._make_user("alice")
        database.add_entry(uid, "github.com", "alice", "p", "n")
        database.add_entry(uid, "google.com", "work@mail", "p", "n")
        self.assertEqual(len(database.get_entries(uid, "git")), 1)
        self.assertEqual(len(database.get_entries(uid, "mail")), 1)
        self.assertEqual(len(database.get_entries(uid, "nothing")), 0)

    def test_users_cannot_access_each_others_entries(self):
        alice = self._make_user("alice")
        bob = self._make_user("bob")
        database.add_entry(alice, "github.com", "alice", "p", "n")
        entry_id = database.get_entries(alice)[0]["id"]

        self.assertEqual(database.get_entries(bob), [])
        self.assertIsNone(database.get_entry(bob, entry_id))
        database.delete_entry(bob, entry_id)  # must not delete alice's entry
        self.assertEqual(len(database.get_entries(alice)), 1)


class TestBackup(unittest.TestCase):
    def test_backup_creates_copy(self):
        with tempfile.TemporaryDirectory() as tmp:
            db_path = os.path.join(tmp, "test.db")
            with mock.patch.object(database, "DATABASE", db_path):
                database.create_database()
                database.register_user("alice", "a@x.com", "h", "s")
                dest = backup.create_backup(os.path.join(tmp, "backups"))
                self.assertTrue(os.path.exists(dest))
                self.assertEqual(len(backup.list_backups(os.path.join(tmp, "backups"))), 1)


if __name__ == "__main__":
    unittest.main()
