"""The data of the assessments and the pages written from it."""
import copy
import unittest

from scripts.assessments import COUNTS, check_errors, curriculum, data_errors, page_errors, pages, read_all


class AssessmentTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data, cls.entries = read_all(), curriculum()

    def test_the_data_and_the_pages(self):
        self.assertEqual(data_errors(self.data, self.entries), [])
        self.assertEqual({kind: len(records) for kind, records in self.data.items()},
                         {kind: 3 * count for kind, count in COUNTS.items()})
        self.assertEqual(page_errors(pages(self.data, self.entries)), [])

    def test_answers_are_not_in_the_page_of_the_statements(self):
        written = pages(self.data, self.entries)
        for record in self.data["quizzes"]:
            level = {"mid-level": "mid"}.get(record["seniority"], record["seniority"])
            self.assertNotIn(record["explanation"]["en"], written["quizzes/%s/README.md" % level])
            self.assertIn(record["explanation"]["en"], written["quizzes/%s/answers/README.md" % level])

    def test_the_right_letters_are_spread(self):
        letters = [record["answer"] for record in self.data["quizzes"] if record["type"] == "choice"]
        for letter in "ABCD":
            self.assertGreaterEqual(letters.count(letter), len(letters) // 6)

    def change(self, kind, **values):
        data = copy.deepcopy(self.data)
        data[kind][0].update(values)
        return "\n".join(data_errors(data, self.entries))

    def test_defects_in_the_data_are_found(self):
        choice = {"type": "choice", "options": [{"en": "a", "pt-BR": "a", "es": "a"}] * 4, "answer": "A"}
        for expected, kind, values in (
                ("expected 12 of each level", "quizzes", {"seniority": "senior"}),
                ("invalid or repeated id", "quizzes", {"id": self.data["quizzes"][1]["id"]}),
                ("different inline code", "quizzes", {"prompt": {"en": "`a`", "pt-BR": "`b`", "es": "`a`"}}),
                ("a text needs the three languages", "questions", {"question": {"en": "a", "es": "a"}}),
                ("four different options", "quizzes", choice),
                ("lessons that are published", "mocks", {"lessons": ["m09.supplier-registry"]}),
                ("rubric of four lines", "questions", {"rubric": []}),
                ("unknown exercise", "challenges", {"exercise": "m11/none"}),
                ("must add up", "mocks", {"minutes": 31}),
                ("unknown ['extra']", "mocks", {"extra": 1})):
            with self.subTest(expected=expected):
                self.assertIn(expected, self.change(kind, **values))

    def test_a_wrong_result_is_found(self):
        program = {"id": "quiz-x", "code": "print(1)", "check": {"run": "python", "output": ["1"]}}
        self.assertEqual(check_errors(program), [])
        self.assertTrue(check_errors(dict(program, code="print(2)")))
        self.assertTrue(check_errors(dict(program, code="print(1); raise SystemExit(3)")))

    def test_a_step_that_fails_before_the_quiz_says_why(self):
        # Nothing listens on port 1. Without the packages of Stockhouse, the step fails too, for another reason.
        quiz = {"id": "sample", "check": {"run": "sql", "output": []}, "code": "SELECT 1"}
        with self.assertRaisesRegex(RuntimeError, r"(?s)sample: tools/sql\.py DROP SCHEMA .* failed with code 1:\n.*rror"):
            check_errors(quiz, "postgresql+psycopg://nobody:nothing@127.0.0.1:1/none")


if __name__ == "__main__":
    unittest.main()
