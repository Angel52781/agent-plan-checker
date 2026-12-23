import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CLI = ROOT / "scripts" / "check.py"

def run(raw=None, path=None):
    args = [sys.executable, str(CLI)]
    if path:
        args.append(str(path))
    return subprocess.run(args, input=raw, text=True, capture_output=True, timeout=10)

def package(identifier, objective="Work", deps=None):
    return {"id": identifier, "objective": objective, "dependsOn": deps or []}

def plan(*packages):
    return json.dumps({"schema":"agent-plan-check.v1","workPackages":list(packages)})

class CheckerTests(unittest.TestCase):
    def codes(self, raw):
        r = run(raw)
        self.assertEqual(r.returncode, 1, r.stderr)
        return {i["code"] for i in json.loads(r.stdout)["issues"]}
    def test_valid_file(self):
        r = run(path=ROOT/"examples"/"plan.json")
        self.assertEqual(r.returncode,0)
        self.assertEqual(json.loads(r.stdout)["verdict"],"STRUCTURE_OK")
    def test_valid_stdin(self):
        self.assertEqual(run(plan(package("a"),package("b",deps=["a"]))).returncode,0)
    def test_broken_file(self):
        r = run(path=ROOT/"examples"/"broken-plan.json")
        self.assertEqual(r.returncode,1)
        self.assertEqual(json.loads(r.stdout)["verdict"],"REVIEW")
    def test_duplicate_id(self):
        self.assertIn("DUPLICATE_ID", self.codes(plan(package("a"),package("a"))))
    def test_missing_objective(self):
        self.assertIn("MISSING_OBJECTIVE",self.codes(plan(package("a"," "))))
    def test_unknown_dep(self):
        self.assertIn("UNKNOWN_DEPENDENCY", self.codes(plan(package("a",deps=["b"]))))
    def test_duplicate_dep(self):
        self.assertIn("DUPLICATE_DEPENDENCY",self.codes(plan(package("a"),package("b",deps=["a","a"]))))
    def test_cycle(self):
        self.assertIn("CYCLE_OR_BLOCKED_BY_CYCLE",self.codes(plan(package("a",deps=["b"]),package("b",deps=["a"]))))
    def test_self_cycle(self):
        self.assertIn("CYCLE_OR_BLOCKED_BY_CYCLE",self.codes(plan(package("a",deps=["a"]))))
    def test_invalid_json(self):
        self.assertEqual(run("{").returncode,2)
    def test_invalid_schema(self):
        self.assertEqual(run("{}").returncode,2)
    def test_large_input(self):
        self.assertEqual(run(" "*1048577).returncode,2)

if __name__ == "__main__":
    unittest.main()
