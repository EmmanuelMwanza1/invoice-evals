import json
import subprocess
import sys
import unittest

from grade import ROOT, grade, unique_keys

REF = json.loads((ROOT / "reference.json").read_text(), object_pairs_hook=unique_keys)
DEMO = (ROOT / "demo.jsonl").read_text().splitlines()


class GradingTests(unittest.TestCase):
    def test_prompts_and_key_align(self):
        cases = json.loads((ROOT / "cases.json").read_text())
        self.assertCountEqual([c["id"] for c in cases], REF.keys())

    def test_perfect_answers_in_reverse_order(self):
        answers = [json.dumps(dict(id=k, status=v["status"], balance=v["balance"]))
                   for k, v in reversed(REF.items())]
        self.assertEqual(grade(answers, REF)["passed"], len(REF))

    def test_diagnostic_report(self):
        report = grade(DEMO, REF)
        self.assertEqual((report["passed"], report["total"]), (9, 12))
        self.assertEqual([x["id"] for x in report["failures"]], ["retry", "pending", "excess"])
        self.assertEqual(report["failures"][-1]["failed"], ["balance"])

    def test_missing_answer_counts_as_failure(self):
        self.assertEqual(len(grade([], REF)["failures"]), len(REF))

    def test_invalid_amount_types(self):
        for value in [False, 0.0, "0", []]:
            with self.subTest(value=value):
                row = json.dumps({"id":"exact", "balance":value, "status":"paid"})
                result = grade([row], {"exact":REF["exact"]})
                self.assertEqual(result["failures"][0]["failed"], ["schema"])

    def test_malformed_batches(self):
        for bad in ['{"id":"unknown"}', DEMO[0], '[2]', 'bad json',
                    '{"id":"exact", "id":"retry"}']:
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                grade([DEMO[0], bad], REF)

    def test_abstention_requires_explicit_null(self):
        for answer in [{"id":"missing","status":"review"},
                       {"id":"missing","status":"review","balance":0}]:
            report = grade([json.dumps(answer)], {"missing": REF["missing"]})
            self.assertEqual(report["passed"], 0)

    def test_strict_exit_status(self):
        result = subprocess.run([sys.executable, "grade.py", "demo.jsonl", "--strict"],
                                cwd=ROOT, text=True, capture_output=True)
        self.assertEqual(result.returncode, 1)
        self.assertEqual(json.loads(result.stdout), grade(DEMO, REF))


if __name__ == "__main__":
    unittest.main()
