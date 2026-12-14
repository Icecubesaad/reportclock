import csv
import io
import json
import os
import subprocess
import sys

from reportclock import build_report, main, render_csv


def test_report_summary_is_deterministic():
    report = build_report()
    assert report["sales"]["order_count"] == 3
    assert report["sales"]["units"] == 6
    assert report["sales"]["revenue"] == 140.0
    assert report["sales"]["by_category"]["books"]["revenue"] == 60.0
    assert report["usage"]["total_requests"] == 1540
    assert report == build_report()


def test_csv_contains_aggregated_rows():
    rows = list(csv.DictReader(io.StringIO(render_csv(build_report()))))
    assert {row["metric"]: row["value"] for row in rows if row["name"] == "all"}["revenue"] == "140.00"
    assert any(row["name"] == "api" and row["value"] == "1200" for row in rows)


def test_dry_run_prints_without_creating_output(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("OUTPUT_DIR", str(tmp_path / "not-created"))
    assert main(["--dry-run", "--format", "json"]) == 0
    assert json.loads(capsys.readouterr().out)["report"] == "daily-summary"
    assert not (tmp_path / "not-created").exists()


def test_cli_writes_both_formats(tmp_path):
    env = dict(os.environ, OUTPUT_DIR=str(tmp_path))
    result = subprocess.run([sys.executable, "reportclock.py", "--format", "both"], env=env, capture_output=True, text=True, check=True)
    assert json.loads((tmp_path / "report.json").read_text())["sales"]["units"] == 6
    assert "revenue" in (tmp_path / "report.csv").read_text()
    assert '"status": "written"' in result.stdout
