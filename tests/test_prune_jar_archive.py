import tempfile
import unittest
from pathlib import Path

from tools.prune_jar_archive import prune_archive


class PruneJarArchiveTests(unittest.TestCase):
    def test_keeps_current_plus_ten_newest_archives(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            archive = root / "archive"
            archive.mkdir()
            (root / "christmas-collection-2.0.62.jar").write_bytes(b"current")
            for version in range(62):
                (archive / f"christmas-collection-2.0.{version}.jar").write_bytes(str(version).encode())

            retained, removed = prune_archive(root, keep_archived=10)

            self.assertEqual(len(retained), 11)
            self.assertEqual(len(removed), 52)
            self.assertEqual(
                {path.name for path in archive.glob("*.jar")},
                {f"christmas-collection-2.0.{version}.jar" for version in range(52, 62)},
            )
            self.assertTrue((root / "christmas-collection-2.0.62.jar").is_file())

    def test_numeric_version_ordering(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            archive = root / "archive"
            archive.mkdir()
            for version in ["2.0.9", "2.0.10", "2.0.11", "2.0.8"]:
                (archive / f"christmas-collection-{version}.jar").write_bytes(b"x")

            retained, removed = prune_archive(root, keep_archived=2)

            self.assertEqual(
                {path.name for path in retained},
                {"christmas-collection-2.0.10.jar", "christmas-collection-2.0.11.jar"},
            )
            self.assertEqual(
                {path.name for path in removed},
                {"christmas-collection-2.0.8.jar", "christmas-collection-2.0.9.jar"},
            )

    def test_removes_archive_duplicate_of_current_root_jar(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            archive = root / "archive"
            archive.mkdir()
            (root / "christmas-collection-2.0.10.jar").write_bytes(b"current")
            (archive / "christmas-collection-2.0.10.jar").write_bytes(b"duplicate")
            (archive / "christmas-collection-2.0.9.jar").write_bytes(b"previous")

            retained, removed = prune_archive(root, keep_archived=10)

            self.assertEqual({path.name for path in retained}, {"christmas-collection-2.0.10.jar", "christmas-collection-2.0.9.jar"})
            self.assertEqual([path.name for path in removed], ["christmas-collection-2.0.10.jar"])
            self.assertTrue((root / "christmas-collection-2.0.10.jar").is_file())


if __name__ == "__main__":
    unittest.main()
