"""Integration checks for content updates and asset validation (no dependencies)."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
PNG = (ROOT / "scripts/fixtures/test.png").read_bytes()


class BuildTests(unittest.TestCase):
    def test_content_and_images(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for name in ("scripts", "templates", "content", "images", "resume", "reports", "projects"):
                if (ROOT / name).exists():
                    shutil.copytree(ROOT / name, root / name)
            shutil.copy2(ROOT / "index.html", root / "index.html")
            def run(*args):
                return subprocess.run([sys.executable, str(root / "scripts/build.py"), *args], capture_output=True, text=True)
            self.assertEqual(run("--check").returncode, 0)
            source = root / "content/projects/morph.json"
            p = json.loads(source.read_text())
            p["slug"] = "test-project"
            p["card"]["title"] = "Test & <project>"
            p["page"]["title"] = "Test & <project>"
            photo = {"path": "images/test-project/photo.png", "alt": "Test photo"}
            p["card"]["cover"] = p["page"]["cover"] = photo
            p["page"]["gallery"] = [photo]
            (root / "content/projects/test-project.json").write_text(json.dumps(p))
            order = root / "content/project-order.json"
            order.write_text(json.dumps(["test-project"] + json.loads(order.read_text())))
            self.assertNotEqual(run().returncode, 0)
            image = root / photo["path"]
            image.parent.mkdir()
            image.write_bytes(PNG)
            result = run()
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(run("--check").returncode, 0)
            home = (root / "index.html").read_text()
            page = (root / "projects/test-project.html").read_text()
            self.assertIn("Test &amp; &lt;project&gt;", home)
            self.assertIn("projects/test-project.html", home)
            self.assertIn("images/test-project/photo.png", home)
            self.assertIn("../images/test-project/photo.png", page)
            self.assertIn('class="shot"', page)
            # Editing an existing project requires regeneration of both views.
            original = json.loads(source.read_text())
            original["card"]["summary"] = "Updated description"
            source.write_text(json.dumps(original))
            self.assertNotEqual(run("--check").returncode, 0)
            self.assertEqual(run().returncode, 0)
            self.assertIn("Updated description", (root / "index.html").read_text())
            def set_month(month):
                p["sort_month"] = month
                (root / "content/projects/test-project.json").write_text(json.dumps(p))

            for month, position in [("2099-12", 0), ("1900-01", -1)]:
                set_month(month)
                self.assertEqual(run().returncode, 0)
                cards = (root / "index.html").read_text().split('data-project="')[1:]
                self.assertTrue(cards[position].startswith('test-project"'))
            set_month("2026-13")
            self.assertNotEqual(run().returncode, 0)
            set_month("1900-01")
            image.unlink()
            self.assertNotEqual(run("--check").returncode, 0)


if __name__ == "__main__":
    unittest.main()
