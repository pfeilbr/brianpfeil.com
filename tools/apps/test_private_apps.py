import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import private_apps as pa  # noqa: E402

DATA = {"apps": [
    {"key": "open", "name": "Open", "url": "https://open.example.com/", "icon": "/images/apps/open.webp"},
    {"key": "vault", "name": "Bob's Vault", "url": "https://vault.example.com/", "icon": "/images/apps/vault.webp", "private": True},
]}
I18N = {"apps_blurb_vault": {"other": "It's mine."}}


class PrivateAppsTest(unittest.TestCase):
    def test_only_private_apps_become_rows(self):
        rows = pa.rows(DATA, I18N)
        self.assertEqual([r["key"] for r in rows], ["vault"])
        self.assertEqual(rows[0]["icon"], "https://brianpfeil.com/images/apps/vault.webp")
        self.assertEqual(rows[0]["blurb"], "It's mine.")

    def test_sql_quotes_text_and_reads_only_for_the_owner(self):
        sql = pa.sync_sql(pa.rows(DATA, I18N), owner="11111111-1111-4111-8111-111111111111")
        self.assertIn("'Bob''s Vault'", sql)
        self.assertIn("auth.uid() = '11111111-1111-4111-8111-111111111111'::uuid", sql)
        self.assertIn("revoke all on apps_portal.private_apps from anon, authenticated", sql)
        self.assertIn("where key not in ('vault')", sql)
        self.assertNotIn("open.example.com", sql)

    def test_no_private_apps_empties_the_table(self):
        sql = pa.sync_sql([])
        self.assertNotIn("insert into", sql)
        self.assertIn("where key not in ('')", sql)


if __name__ == "__main__":
    unittest.main()
