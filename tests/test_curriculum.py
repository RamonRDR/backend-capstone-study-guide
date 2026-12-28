import copy
import unittest

from scripts.validate import ROOT
from scripts.validate_curriculum import (
    MANIFEST, SCHEMA, parse_json, validate_manifest, validate_repository, schema_errors,
    windows_reserved_component,
)


# Modules whose lessons are all published; extend once per module sprint.
PUBLISHED_MODULES = ("M00", "M01", "M02", "M03", "M04", "M05", "M06", "M07", "M08", "M10")
PUBLISHED_ENTRIES = ()

class CurriculumTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        errors = validate_repository()
        if errors:
            raise AssertionError(errors)
        cls.published = parse_json((ROOT / MANIFEST).read_text(encoding="utf-8"))
        cls.manifest = copy.deepcopy(cls.published)
        cls.manifest["status"] = "planned"
        for module in cls.manifest["modules"]:
            for entry in module["entries"]:
                entry["status"] = "planned"
        cls.schema = parse_json((ROOT / SCHEMA).read_text(encoding="utf-8"))
        cls.fixtures = parse_json((ROOT / "tests/fixtures/curriculum/negative-cases.json").read_text(encoding="utf-8"))

    def test_repository_manifest(self):
        self.assertEqual(validate_repository(), [])

    def test_planned_inventory(self):
        modules = self.manifest["modules"]
        self.assertEqual(len(modules), 12)
        entries = [e for m in modules for e in m["entries"]]
        self.assertEqual(len(entries), 96)
        self.assertEqual(sum(e["type"] == "lesson" for e in entries), 68)
        self.assertEqual(sum(e["type"] == "project" for e in entries), 8)
        self.assertEqual(sum(e["type"] == "reference-category" for e in entries), 12)
        self.assertEqual(sum(e["type"] == "assessment" for e in entries), 8)
        self.assertEqual(sum(e.get("targetEntries", 0) for e in entries), 100)
        projects = [e["recommendedSeniority"] for e in modules[9]["entries"]]
        self.assertEqual([projects.count(level) for level in ("junior", "mid-level", "senior")], [3, 3, 2])
        self.assertTrue(all(e["status"] == "planned" for e in entries))
        actual = [e for m in self.published["modules"] for e in m["entries"]]
        self.assertEqual([e["id"] for e in actual if e["status"] == "published"],
                         [e["id"] for e in actual if e["moduleId"] in PUBLISHED_MODULES or e["id"] in PUBLISHED_ENTRIES])
        self.assertEqual(self.published["status"], "planned" if not PUBLISHED_MODULES else "in-progress")

    def test_negative_fixtures(self):
        for fixture in self.fixtures:
            with self.subTest(case=fixture["name"]):
                data = copy.deepcopy(self.manifest)
                target = data
                for component in fixture["path"][:-1]:
                    target = target[component]
                key = fixture["path"][-1]
                if fixture.get("remove"):
                    del target[key]
                else:
                    target[key] = fixture["value"]
                errors = validate_manifest(data, self.schema)
                self.assertTrue(any(fixture["expect"] in error for error in errors), errors)

    def test_duplicate_json_keys(self):
        for document in ('{"a":1,"a":2}', '{"nested":{"x":1,"x":2}}'):
            with self.assertRaisesRegex(ValueError, "duplicate JSON key"):
                parse_json(document)

    def test_nonstandard_json_constants(self):
        for token in ("NaN", "Infinity", "-Infinity"):
            with self.assertRaisesRegex(ValueError, "invalid JSON constant"):
                parse_json('{"a":' + token + '}')

    def test_planned_path_is_not_published(self):
        path = self.manifest["modules"][0]["entries"][0]["localizedPaths"]["en"]
        self.assertTrue(any("planned path already tracked" in e
                            for e in validate_manifest(self.manifest, self.schema, [path])))

    def test_case_insensitive_tracked_path_collisions(self):
        path = self.manifest["modules"][0]["entries"][0]["localizedPaths"]["en"]
        for tracked in (path.lower(), path.upper(), path.replace("README", "ReadMe")):
            with self.subTest(tracked=tracked):
                errors = validate_manifest(self.manifest, self.schema, [tracked])
                self.assertTrue(any("planned path already tracked" in e for e in errors), errors)

    def test_tracked_file_directory_conflicts(self):
        path = self.manifest["modules"][0]["entries"][0]["localizedPaths"]["en"]
        folder = path.rsplit("/", 1)[0]
        for tracked in (folder, folder.upper(), "modules/M00",
                        path + "/nested.md", path.lower() + "/nested.md"):
            with self.subTest(tracked=tracked):
                errors = validate_manifest(self.manifest, self.schema, [tracked])
                self.assertTrue(any("tracked file/directory conflict" in e for e in errors), errors)
        # A shared directory and a similar but distinct sibling are legal.
        self.assertEqual(validate_manifest(self.manifest, self.schema,
                         [folder + "/notes.txt", folder + "-extra/README.md"]), [])

    def test_windows_reserved_names_rejected(self):
        # Pure metadata mutations: no reserved filesystem paths are created.
        original = self.manifest["modules"][0]["entries"][0]["id"]
        names = ("con", "prn", "aux", "nul",
                 *("com" + str(i) for i in range(1, 10)),
                 *("lpt" + str(i) for i in range(1, 10)))
        for name in names:
            with self.subTest(name=name):
                data = copy.deepcopy(self.manifest)
                entry = data["modules"][0]["entries"][0]
                entry["id"] = "m00." + name
                for locale, suffix in zip(("en", "pt-BR", "es"), ("", ".pt-BR", ".es")):
                    entry["localizedPaths"][locale] = "modules/m00/" + name + "/README" + suffix + ".md"
                for module in data["modules"]:
                    for item in module["entries"]:
                        item["prerequisites"] = [entry["id"] if p == original else p
                                                 for p in item["prerequisites"]]
                errors = validate_manifest(data, self.schema)
                self.assertTrue(any("Windows reserved path component" in e for e in errors), errors)
        for component in ("CON.txt", "NUL", "COM¹", "LPT².log", "CONIN$", "CONOUT$"):
            with self.subTest(component=component):
                self.assertEqual(windows_reserved_component("folder/" + component + "/README.md"), component)
        for component in ("console", "com0", "com10", "lpt10", "auxiliary"):
            self.assertIsNone(windows_reserved_component("folder/" + component + "/README.md"))

    def test_module_count_is_fixed(self):
        data = copy.deepcopy(self.manifest)
        data["modules"].append(copy.deepcopy(data["modules"][-1]))
        self.assertTrue(any("invalid array length" in e for e in validate_manifest(data, self.schema)))

    def test_standard_inventory_values(self):
        inventory = self.manifest["inventory"]
        self.assertEqual(inventory["quizzes"], [12, 12, 12])
        self.assertEqual(inventory["challenges"], [4, 4, 4])
        self.assertEqual(inventory["technicalQuestions"], [8, 8, 8])
        self.assertEqual(sum(inventory["quizzes"]) + sum(inventory["challenges"])
                         + sum(inventory["technicalQuestions"]) + sum(inventory["mocks"]),
                         inventory["assessmentRecords"])

    def test_unknown_schema_keyword(self):
        self.assertTrue(schema_errors({}, {"unsupported": True}))


if __name__ == "__main__":
    unittest.main()
