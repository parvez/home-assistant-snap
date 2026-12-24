"""Tests for update_ha_releases.py. They use no network."""

from datetime import date
import unittest

import update_ha_releases as u


def store(*items):
    return {"channel-map": [
        {"channel": {"track": t, "risk": r, "architecture": a}, "version": v}
        for t, r, v in items for a in ("amd64", "arm64")
    ]}


def release(version, *arches, draft=False):
    tag = f"{version}-selfbuild"
    return {"tag_name": tag, "draft": draft, "html_url": f"https://x/{tag}",
            "assets": [{"name": f"home-assistant-snap_{version}_{a}.snap{end}"}
                       for a in arches for end in ("", ".sha256")]}


ORIGINAL = store(("latest", "stable", "2025.10.4"), ("2025.10", "stable", "2025.10.4"),
                 ("2025.12", "stable", "2025.12.5"),
                 ("latest", "edge", "2025.12.5"))
THIS = store(("latest", "stable", "2026.12.3"))
RELEASES = [release("2026.12.3", "amd64", "arm64"), release("2026.9.4", "arm64"),
            release("2027.1.0", "amd64", "arm64", draft=True)]
TEXT = "# T\n\nLast checked: 1 May 2020.\n\n" + u.HEADER


class UpdateTest(unittest.TestCase):
    def test_rows(self):
        # 2025.10.4 is older than FIRST_VERSION, so it is left out.
        self.assertEqual(u.build_rows(RELEASES, ORIGINAL, THIS).splitlines(), [
            f"| [2026.12.3]({u.CORE_URL}2026.12.3) | — | [2026.12.3-selfbuild]"
            "(https://x/2026.12.3-selfbuild), Snap Store `latest/stable` |",
            f"| [2026.9.4]({u.CORE_URL}2026.9.4) | — | [2026.9.4-selfbuild]"
            "(https://x/2026.9.4-selfbuild) (arm64 only) |",
            f"| [2025.12.5]({u.CORE_URL}2025.12.5) | `2025.12/stable`, `latest/edge` | — |",
        ])

    def test_empty_source_is_refused(self):
        for args in (([], ORIGINAL, THIS), (RELEASES, store(), THIS),
                     (RELEASES, ORIGINAL, store())):
            with self.assertRaises(ValueError):
                u.build_rows(*args)

    def test_date_changes_only_with_the_table(self):
        new = u.update_text(TEXT, "| a |\n", date(2027, 1, 7))
        self.assertIn("Last checked: 7 January 2027.\n", new)
        self.assertTrue(new.endswith(u.HEADER + "| a |\n"))
        self.assertEqual(u.update_text(new, "| a |\n", date(2027, 2, 1)), new)

    def test_unexpected_page_is_refused(self):
        with self.assertRaises(ValueError):
            u.update_text("no table", "| a |\n", date(2027, 1, 7))


if __name__ == "__main__":
    unittest.main()
