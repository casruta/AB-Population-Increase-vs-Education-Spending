import tempfile
import unittest
from pathlib import Path

from PIL import Image, PngImagePlugin

from check_fiscal_publication import CSV_PATH, PNG_PATH, check_publication


class FiscalPublicationTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.published, self.rebuilt = (Path(temp.name) / name for name in ("published", "rebuilt"))
        for root, ending in ((self.published, "\r\n"), (self.rebuilt, "\n")):
            table, chart = root / CSV_PATH, root / PNG_PATH
            table.parent.mkdir(parents=True)
            chart.parent.mkdir(parents=True)
            table.write_bytes((ending.join(("year,index", "2025,85.448256")) + ending).encode())
            metadata = PngImagePlugin.PngInfo()
            metadata.add_text("origin", root.name)
            Image.new("RGBA", (2, 2), (250, 250, 250, 255)).save(chart, pnginfo=metadata)

    def test_identical_outputs_allow_line_endings_and_png_metadata(self):
        check_publication(self.published, self.rebuilt)

    def test_rejects_stale_csv_cell(self):
        (self.published / CSV_PATH).write_text("year,index\n2025,85.448257\n", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "published CSV differs on row 2"):
            check_publication(self.published, self.rebuilt)

    def test_rejects_stale_chart_pixel(self):
        file = self.published / PNG_PATH
        with Image.open(file) as published:
            changed = published.copy()
        changed.putpixel((1, 1), (249, 250, 250, 255))
        changed.save(file)
        with self.assertRaisesRegex(ValueError, "published chart pixels differ"):
            check_publication(self.published, self.rebuilt)

    def test_rejects_missing_output(self):
        (self.rebuilt / PNG_PATH).unlink()
        with self.assertRaisesRegex(ValueError, "Missing publication output"):
            check_publication(self.published, self.rebuilt)


if __name__ == "__main__":
    unittest.main()
