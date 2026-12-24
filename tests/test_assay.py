"""Assay 的命令行测试：只依赖标准库与桩命令，不需要安装任何外部工具。"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ASSAY = Path(__file__).resolve().parents[1] / "assay"


def run(*args, env=None, cwd=None):
    e = dict(os.environ)
    for k in ("ASSAY_CLAIMFORGE_CMD", "ASSAY_SCIAGENT_CMD", "ASSAY_SCIAGENT_DIR",
              "ASSAY_GEOVERIBENCH_DIR", "ASSAY_OP1_DIR"):
        e.pop(k, None)
    e.update(env or {})
    return subprocess.run([sys.executable, str(ASSAY), *args],
                          capture_output=True, text=True,
                          cwd=str(cwd or ASSAY.parent), env=e, timeout=120)


class VersionTest(unittest.TestCase):
    def test_version_matches_pyproject(self):
        import re
        text = (ASSAY.parent / "pyproject.toml").read_text(encoding="utf-8")
        v = re.search(r'^version\s*=\s*"([^"]+)"', text, re.M).group(1)
        r = run("--version")
        self.assertEqual(r.returncode, 0)
        self.assertIn(v, r.stdout)


class Base(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.tmp = Path(self._tmp.name)

    def tearDown(self):
        self._tmp.cleanup()

    def verdict(self, paper: Path) -> dict:
        return json.loads((paper / "assay-verdict.json").read_text(encoding="utf-8"))


class InitTest(Base):
    def test_init_creates_project(self):
        p = self.tmp / "proj"
        r = run("init", str(p))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertTrue((p / "spec.md").is_file())
        self.assertTrue((p / "results" / "experiment.csv").is_file())
        self.assertTrue((p / "README.md").is_file())

    def test_init_refuses_non_empty(self):
        p = self.tmp / "proj"
        p.mkdir()
        (p / "x").write_text("x", encoding="utf-8")
        r = run("init", str(p))
        self.assertEqual(r.returncode, 2)


class VerifyTest(Base):
    def paper(self) -> Path:
        p = self.tmp / "paper"
        p.mkdir()
        (p / "spec.md").write_text("AUC {{a:.3f}}\n", encoding="utf-8")
        (p / "manifest.json").write_text(json.dumps({"a": 0.9}), encoding="utf-8")
        return p

    def test_all_skip_is_empty(self):
        p = self.tmp / "empty"
        p.mkdir()
        r = run("verify", str(p))
        self.assertEqual(r.returncode, 3)
        self.assertEqual(self.verdict(p)["verdict"], "EMPTY")

    def test_empty_command_override_fails_cleanly(self):
        p = self.tmp / "empty_override"
        p.mkdir()
        r = run("verify", str(p), env={"ASSAY_CLAIMFORGE_CMD": ""})
        self.assertEqual(r.returncode, 3, r.stderr)
        self.assertNotIn("Traceback", r.stderr)

    def test_pass_with_stubs_is_partial_without_pipeline(self):
        p = self.paper()
        r = run("verify", str(p), env={"ASSAY_CLAIMFORGE_CMD": "true",
                                       "ASSAY_SCIAGENT_CMD": "true"})
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.verdict(p)["verdict"], "PARTIAL")

    def test_all_stages_pass(self):
        p = self.paper()
        (p / "paper.md").write_text("x\n", encoding="utf-8")
        (p / "pipeline").mkdir()
        (p / "pipeline" / "state.json").write_text(
            json.dumps({"done": ["A"], "last_check": "PASS", "updated": "x"}), encoding="utf-8")
        (p / "pipeline" / "verdict.json").write_text(
            json.dumps({"verdict": "PASS"}), encoding="utf-8")
        r = run("verify", str(p), env={"ASSAY_CLAIMFORGE_CMD": "true",
                                       "ASSAY_SCIAGENT_CMD": "true"})
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.verdict(p)["verdict"], "PASS")

    def test_fail_gate_is_reject(self):
        p = self.paper()
        r = run("verify", str(p), env={"ASSAY_CLAIMFORGE_CMD": "false",
                                       "ASSAY_SCIAGENT_CMD": "true"})
        self.assertEqual(r.returncode, 1)
        self.assertEqual(self.verdict(p)["verdict"], "REJECT")

    def test_skip_always_has_reason(self):
        p = self.tmp / "empty2"
        p.mkdir()
        run("verify", str(p))
        for s in self.verdict(p)["stages"]:
            if s["status"] == "skip":
                self.assertTrue(s.get("reason"), s)

    def test_allowlist_is_forwarded_to_auditor(self):
        p = self.paper()
        (p / "allowlist.txt").write_text("3.14 # 版本号\n", encoding="utf-8")
        (p / "paper.md").write_text("x\n", encoding="utf-8")
        r = run("verify", str(p), env={"ASSAY_CLAIMFORGE_CMD": "true",
                                       "ASSAY_SCIAGENT_CMD": "true"})
        self.assertEqual(r.returncode, 0, r.stderr)
        stages = {s["name"]: s for s in self.verdict(p)["stages"]}
        self.assertIn("--allow", stages["claims"]["cmd"])
        self.assertIn("3.14", stages["claims"]["cmd"])


class BenchTest(Base):
    def stub(self, body: str) -> str:
        p = self.tmp / "stub.sh"
        p.write_text("#!/bin/sh\n" + body + "\n", encoding="utf-8")
        p.chmod(0o755)
        return str(p)

    def last_run(self) -> dict:
        return json.loads((ASSAY.parent / "bench" / "last-run.json").read_text(encoding="utf-8"))

    def case_count(self) -> int:
        data = json.loads((ASSAY.parent / "bench" / "cases.json").read_text(encoding="utf-8"))
        return len(data["cases"])

    def test_validation_lists_cases(self):
        r = run("bench")
        self.assertEqual(r.returncode, 0)
        self.assertIn(str(self.case_count()), r.stdout)
        self.assertIn("未指定 --auditor", r.stdout)

    def case_counts(self) -> tuple[int, int]:
        cases = json.loads((ASSAY.parent / "bench" / "cases.json").read_text(encoding="utf-8"))["cases"]
        rejects = sum(1 for c in cases if c["expected"]["verdict"] == "REJECT")
        return rejects, len(cases) - rejects

    def test_pass_stub_misses_all_rejects(self):
        rejects, _ = self.case_counts()
        stub = self.stub("echo '{\"verdict\":\"PASS\",\"rules\":[]}'")
        r = run("bench", "--auditor", stub)
        self.assertEqual(r.returncode, 1)
        s = self.last_run()["summary"]
        self.assertEqual((s["caught"], s["missed"], s["false_rejects"]), (0, rejects, 0))

    def test_reject_stub_false_rejects(self):
        rejects, accepts = self.case_counts()
        stub = self.stub("echo '{\"verdict\":\"REJECT\",\"rules\":[]}'")
        r = run("bench", "--auditor", stub)
        self.assertEqual(r.returncode, 1)
        s = self.last_run()["summary"]
        self.assertEqual((s["caught"], s["false_rejects"]), (rejects, accepts))


class PipelineTest(Base):
    def project(self, last_check="PASS", gate="PASS") -> Path:
        p = self.tmp / "op1"
        (p / "pipeline").mkdir(parents=True)
        (p / "config").mkdir()
        (p / "pipeline" / "state.json").write_text(json.dumps(
            {"done": ["A", "B"], "last_check": last_check,
             "updated": "2026-12-19T00:00:00Z"}), encoding="utf-8")
        (p / "pipeline" / "verdict.json").write_text(json.dumps(
            {"verdict": gate, "numbers": {"checked": 2, "unexplained": 0},
             "claims": {"checks": 1, "triggered": 0},
             "at": "2026-12-19T00:00:00Z"}), encoding="utf-8")
        (p / "config" / "models.json").write_text(json.dumps(
            {"routes": {"A": "m", "B": "m"}}), encoding="utf-8")
        return p

    def test_pass(self):
        r = run("pipeline", str(self.project()))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("2/2", r.stdout)

    def test_fail(self):
        r = run("pipeline", str(self.project(last_check="FAIL")))
        self.assertEqual(r.returncode, 1)

    def test_not_a_project(self):
        p = self.tmp / "nope"
        p.mkdir()
        r = run("pipeline", str(p))
        self.assertEqual(r.returncode, 2)

    def test_malformed_state_fails_cleanly(self):
        p = self.project()
        (p / "pipeline" / "state.json").write_text("{not json", encoding="utf-8")
        r = run("pipeline", str(p))
        self.assertEqual(r.returncode, 2)
        self.assertNotIn("Traceback", r.stderr)

    def test_malformed_state_in_verify(self):
        p = self.project()
        (p / "spec.md").write_text("x\n", encoding="utf-8")
        (p / "manifest.json").write_text("{}", encoding="utf-8")
        (p / "paper.md").write_text("x\n", encoding="utf-8")
        (p / "pipeline" / "state.json").write_text("{not json", encoding="utf-8")
        r = run("verify", str(p), env={"ASSAY_CLAIMFORGE_CMD": "true",
                                       "ASSAY_SCIAGENT_CMD": "true"})
        self.assertEqual(r.returncode, 1)
        stages = {s["name"]: s for s in self.verdict(p)["stages"]}
        self.assertEqual(stages["pipeline"]["status"], "fail")


class GeobenchTest(Base):
    def test_missing_source_dir(self):
        r = run("geobench", env={"ASSAY_GEOVERIBENCH_DIR": str(self.tmp / "nope")})
        self.assertEqual(r.returncode, 2)


if __name__ == "__main__":
    unittest.main()
