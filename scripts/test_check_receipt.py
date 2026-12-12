"""Synthetic identity/finding failures, not actual integration evidence."""

from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from check_receipt import compare_install, package_inventory, validate_receipt


def ready():
    source = {"commit": "a" * 40, "tree": "b" * 40}
    return {"state": "ready", "source": source,
            "tested": {"source": source, "artifact": "test-log"},
            "reviewed": {"source": source, "artifact": "review-report"},
            "authorization": {"status": "granted", "source": source,
                              "action": "integrate", "evidence": "owner-instruction"},
            "findings": [], "checks": [{"command": "check", "outcome": "passed", "artifact": "log"}]}


class ReceiptTest(unittest.TestCase):
    def test_receipt_needs_nonblank_text_and_observed_integration(self):
        for field in ("command", "artifact"):
            receipt = ready()
            receipt["checks"][0][field] = "  "
            self.assertTrue(validate_receipt(receipt))
        for value in ("  ", True, "<actual instruction>", "TBD"):
            receipt = ready()
            receipt["authorization"]["evidence"] = value
            self.assertTrue(validate_receipt(receipt))
        receipt = ready()
        receipt["state"] = "integrated"
        receipt["integration"] = dict(candidate=receipt["source"], commit="c" * 40,
                                      tree="b" * 40, artifact="integration-log")
        self.assertTrue(validate_receipt(receipt))

    def test_ready_and_integrated(self):
        receipt = ready()
        self.assertEqual(validate_receipt(receipt, receipt["source"]), [])
        receipt["state"] = "integrated"
        receipt["integration"] = {"candidate": receipt["source"], "commit": "c" * 40,
                                  "tree": "b" * 40, "artifact": "integration-log"}
        self.assertEqual(validate_receipt(receipt, receipt["source"],
                                         {"commit": "c" * 40, "tree": "b" * 40}), [])

    def test_incomplete_blocked_superseded_denied_stale_sources(self):
        for state in ("draft", "blocked", "superseded", "invented"):
            receipt = ready()
            receipt["state"] = state
            with self.subTest(state=state):
                self.assertTrue(validate_receipt(receipt))
        for role in ("tested", "reviewed", "authorization"):
            receipt = ready()
            receipt[role] = {**receipt[role], "source": {"commit": "d" * 40, "tree": "b" * 40}}
            with self.subTest(role=role):
                self.assertTrue(validate_receipt(receipt))
        receipt = ready()
        receipt["authorization"]["status"] = "denied"
        self.assertTrue(validate_receipt(receipt))
        self.assertTrue(validate_receipt(ready(), {"commit": "d" * 40, "tree": "b" * 40}))

    def test_open_blocking_findings_and_failed_checks(self):
        receipt = ready()
        receipt["findings"] = [{"id": "F1", "blocking": True, "status": "deferred", "evidence": "report"}]
        self.assertTrue(validate_receipt(receipt))
        receipt["findings"][0]["status"] = "resolved"
        self.assertEqual(validate_receipt(receipt), [])
        receipt["checks"][0]["outcome"] = "failed"
        self.assertTrue(validate_receipt(receipt))

    def test_integration_tree_drift(self):
        receipt = ready()
        receipt["state"] = "integrated"
        receipt["integration"] = {"candidate": receipt["source"], "commit": "c" * 40,
                                  "tree": "d" * 40, "artifact": "log"}
        self.assertTrue(validate_receipt(receipt))

    def test_comparison_distinguishes_missing_changed_extra_and_exact_files(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "plugin.json").write_bytes(b"{}")
            (root / "nested").mkdir()
            (root / "nested" / "guide.md").write_bytes(b"example\r\n")
            (root / "rule.md").write_bytes(b"rule")
            expected = package_inventory(root, ["plugin.json", "nested/guide.md", "rule.md"])
            self.assertTrue(compare_install(expected, root)["matches"])
            (root / "rule.md").unlink()
            (root / "nested" / "guide.md").write_bytes(b"example\n")
            (root / "new.md").write_bytes(b"extra")
            self.assertEqual(compare_install(expected, root), {
                "matches": False, "missing": ["rule.md"],
                "different": ["nested/guide.md"], "extra": ["new.md"]})
            self.assertEqual((root / "new.md").read_bytes(), b"extra")

    def test_linked_subtree_is_rejected_before_content_comparison(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "plugin.json").write_bytes(b"{}")
            (root / "alias").mkdir()
            with patch("check_receipt.linked_entry", side_effect=lambda path: path.name == "alias"):
                with self.assertRaisesRegex(ValueError, "linked installation entry"):
                    compare_install({"files": {}}, root)

    def test_installation_root_must_contain_manifest(self):
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaisesRegex(ValueError, "package directory"):
                compare_install({"files": {}}, directory)

    def test_inventory_exact_bytes_order_and_scope(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "one").write_bytes(b"a\r\n")
            (root / "two").write_bytes(b"b\n")
            first = package_inventory(root, ["one", "two"])
            self.assertEqual(first, package_inventory(root, ["two", "one"]))
            (root / "one").write_bytes(b"a\n")
            self.assertNotEqual(first["digest"], package_inventory(root, ["one", "two"])["digest"])
            with self.assertRaises(ValueError):
                package_inventory(root, ["../outside"])


if __name__ == "__main__":
    unittest.main()
