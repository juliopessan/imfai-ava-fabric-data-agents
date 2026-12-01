"""
Tests for the Headroom PoC runner (reports/headroom/scripts/headroom_poc.py).

Validation only: these tests exercise the PoC as it is (mock estimator path,
since the `headroom` package is not a dependency) and check the validation report.
"""

import json
import re
import subprocess
import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[3]
POC_SCRIPT = REPO_ROOT / "reports" / "headroom" / "scripts" / "headroom_poc.py"
SMALL_INPUT = REPO_ROOT / "reports" / "headroom" / "test-data" / "test-schema-full.json"
REPORT = REPO_ROOT / "reports" / "headroom" / "POC-VALIDATION-REPORT.md"


def run_poc(*args):
    return subprocess.run(
        [sys.executable, str(POC_SCRIPT), *args],
        capture_output=True,
        text=True,
        cwd=REPO_ROOT,
    )


class TestHeadroomPocMainFlow:
    """Main flow: valid artifact in, observable result out."""

    def test_runner_reports_result_and_saves_json(self, tmp_path):
        out = tmp_path / "result.json"
        proc = run_poc(
            "--input", str(SMALL_INPUT), "--agent", "data-architect", "--output", str(out)
        )
        assert proc.returncode == 0, proc.stderr
        assert "HEADROOM TOKEN COMPRESSION PoC RESULTS" in proc.stdout

        data = json.loads(out.read_text(encoding="utf-8"))
        assert data["agent"] == "data-architect"
        compression = data["compression"]
        # Without the headroom package the PoC can only produce an estimate.
        assert compression["method"].startswith("MOCK_ESTIMATE")
        assert (
            compression["inputTokens"] - compression["outputTokens"]
            == compression["tokensSaved"]
        )

    def test_missing_arguments_rejected(self):
        proc = run_poc("--agent", "data-architect")
        assert proc.returncode == 2
        assert "--input" in proc.stderr


class TestHeadroomPocFailures:
    """Failure flow: bad input is reported and the runner exits non-zero."""

    def test_missing_file_fails(self, tmp_path):
        proc = run_poc("--input", str(tmp_path / "nope.json"), "--agent", "x")
        assert proc.returncode == 1
        assert "File not found" in proc.stdout

    def test_invalid_json_fails(self, tmp_path):
        bad = tmp_path / "bad.json"
        bad.write_text("not json", encoding="utf-8")
        proc = run_poc("--input", str(bad), "--agent", "x")
        assert proc.returncode == 1
        assert "Invalid JSON" in proc.stdout


class TestValidationReport:
    """The validation report must not present unobserved metrics as numbers."""

    @pytest.fixture
    def report_text(self):
        assert REPORT.exists(), "validation report missing"
        return REPORT.read_text(encoding="utf-8")

    def test_report_records_command_result_and_limitations(self, report_text):
        for heading in ("## Command executed", "## Observed result", "## Limitations"):
            assert heading in report_text
        assert "headroom_poc.py" in report_text

    def test_not_run_metrics_have_no_numeric_value(self, report_text):
        rows = [l for l in report_text.splitlines() if "NOT_RUN" in l and l.startswith("|")]
        assert rows, "expected at least one NOT_RUN metric row"
        for row in rows:
            value_cell = row.split("|")[2]
            assert "NOT_RUN" in value_cell
            assert not re.search(r"\d", value_cell), row
