import shutil
import tempfile
import unittest
from pathlib import Path

from scripts import validate_assets as assets


class VisualIdentityTests(unittest.TestCase):
    def test_published_inventory(self):
        self.assertEqual(assets.validate(), [])

    def test_png_requires_signature_and_ihdr(self):
        data = (assets.ROOT / assets.HUB / "banner.png").read_bytes()
        self.assertEqual(assets.png_size(data), (1280, 400))
        with self.assertRaisesRegex(ValueError, "invalid PNG header"):
            assets.png_size(data[:12] + b"IDAT" + data[16:])

    def test_svg_rejects_shapes_and_attributes_outside_subset(self):
        source = (
            '<svg xmlns="http://www.w3.org/2000/svg" width="207" height="34" '
            'viewBox="0 0 207 34" role="img" aria-labelledby="title">'
            '<title id="title">Study Capstone</title>{}</svg>'
        )
        for body, issue in (
            ('<image/>', "forbidden SVG element image"),
            ('<script/>', "forbidden SVG element script"),
            ('<animate/>', "forbidden SVG element animate"),
            ('<text>Live text</text>', "forbidden SVG element text"),
            ('<path href="https://example.com"/>', "forbidden SVG attribute href"),
            ('<path onload="handler()"/>', "forbidden SVG attribute onload"),
            ('<path fill="url(https://example.com/paint)"/>', "must point to a local ID"),
            ('<path fill="url(#missing)"/>', "must point to a local ID"),
        ):
            with self.subTest(body=body), self.assertRaisesRegex(ValueError, issue):
                assets.parse_svg(source.format(body).encode(), (207, 34))
        with self.assertRaisesRegex(ValueError, "processing instructions"):
            assets.parse_svg(b'<?xml-stylesheet href="style.css"?>' + source.format("").encode(), (207, 34))
        with self.assertRaisesRegex(ValueError, "dimensions"):
            assets.parse_svg(source.format("").encode(), (208, 34))
        markup = source.format("").replace('aria-labelledby="title"', 'aria-labelledby="other"')
        with self.assertRaisesRegex(ValueError, "title reference"):
            assets.parse_svg(markup.encode(), (207, 34))

    def test_legacy_badge_keeps_live_text_and_local_clip(self):
        path = assets.ROOT / assets.LANG / "language-en-v2.svg"
        _, title = assets.parse_svg(path.read_bytes(), (207, 34), legacy_text=True)
        self.assertTrue(title)

    def test_card_counts_checked_in_outlines_and_title(self):
        data = (assets.ROOT / assets.HUB / "study-guide-card.svg").read_bytes()
        metrics = assets.card_metrics(assets.ROOT)
        svg, title = assets.parse_svg(data, (640, 400))
        assets.check_card(svg, title, metrics)
        with self.assertRaisesRegex(ValueError, "title counts differ"):
            assets.check_card(svg, "Backend Capstone Study Guide — distant total", metrics)

        count_node = next(
            node for node in svg.findall(assets.SVG + "g") if node.get("aria-label") == str(metrics["Entries"])
        )
        count_node.set("aria-label", str(metrics["Entries"] + 1))
        with self.assertRaisesRegex(ValueError, "card counts differ"):
            assets.check_card(svg, title, metrics)

    def test_changed_missing_and_extra_files_are_refused(self):
        folder = Path(tempfile.mkdtemp(prefix="assets-"))
        self.addCleanup(shutil.rmtree, folder, True)
        for path in (assets.ASSETS, Path("curriculum"), Path("assessments")):
            shutil.copytree(assets.ROOT / path, folder / path)
        self.assertEqual(assets.validate(folder), [])
        logo, badge = folder / assets.HUB / "logo.svg", folder / assets.HUB / "study-git-en.svg"
        original = logo.read_bytes()
        logo.write_bytes(original + b" ")
        self.assertEqual(assets.validate(folder), [f"{assets.HUB / 'logo.svg'}: SHA-256 differs from provenance"])
        logo.write_bytes(original)
        (folder / assets.HUB / "extra.svg").write_bytes(original)
        self.assertEqual(assets.validate(folder), [f"{assets.HUB / 'extra.svg'}: unexpected asset"])
        (folder / assets.HUB / "extra.svg").unlink()
        badge.unlink()
        self.assertEqual(assets.validate(folder), [f"{assets.HUB / 'study-git-en.svg'}: missing asset"])
        # A new published entry makes the card wrong until it is drawn again.
        shutil.copyfile(assets.ROOT / assets.HUB / "study-git-en.svg", badge)
        bank = folder / "assessments/quizzes.json"
        value = assets.json.loads(bank.read_text(encoding="utf-8"))
        value.pop()
        bank.write_text(assets.json.dumps(value), encoding="utf-8")
        self.assertEqual(assets.validate(folder),
                         [f"{assets.HUB / 'study-guide-card.svg'}: card counts differ from the curriculum"])

    def test_each_rule_is_applied_to_the_files(self):
        folder = Path(tempfile.mkdtemp(prefix="assets-"))
        self.addCleanup(shutil.rmtree, folder, True)
        for path in (assets.ASSETS, Path("curriculum"), Path("assessments")):
            shutil.copytree(assets.ROOT / path, folder / path)
        record = folder / assets.PROVENANCE
        original = assets.json.loads(record.read_text(encoding="utf-8"))

        def errors(name, data):
            """Change one file and its recorded hash, so only the other rules can refuse it."""
            path = folder / assets.HUB / name
            before = path.read_bytes()
            changed = assets.json.loads(assets.json.dumps(original))
            changed["ownExports"][(assets.HUB / name).as_posix()] = assets.hashlib.sha256(data).hexdigest()
            path.write_bytes(data)
            record.write_text(assets.json.dumps(changed), encoding="utf-8")
            found = assets.validate(folder)
            path.write_bytes(before)
            record.write_text(assets.json.dumps(original), encoding="utf-8")
            return found

        hub = folder / assets.HUB
        self.assertEqual(errors("logo.png", (hub / "banner.png").read_bytes()),
                         [f"{assets.HUB / 'logo.png'}: PNG dimensions differ"])
        self.assertEqual(errors("study-backend-capstone-es.svg", (hub / "study-backend-capstone-en.svg").read_bytes()),
                         [f"{assets.HUB / 'study-backend-capstone-es.svg'}: study badge title differs from the locale"])
        for name in ("README.md", "README.pt-BR.md", "README.es.md"):
            page = hub / name
            page.write_text(page.read_text(encoding="utf-8").replace("(logo.svg)", "(logo.png)"), encoding="utf-8")
            expected = ("asset README does not link every original export" if name == "README.es.md"
                        else "asset README links differ across locales")
            self.assertIn(expected, assets.validate(folder))
        changed = assets.json.loads(assets.json.dumps(original))
        changed["sharedCopies"]["docs/assets/other.svg"] = "0" * 64
        record.write_text(assets.json.dumps(changed), encoding="utf-8")
        self.assertIn("sharedCopies: provenance inventory differs", assets.validate(folder))


if __name__ == "__main__":
    unittest.main()
