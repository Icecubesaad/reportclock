#!/usr/bin/env python3
"""Generate deterministic reports from synthetic demonstration records."""
import argparse
import csv
import io
import json
import os
from pathlib import Path
import sys

SALES = (
    {"date": "2026-12-01", "category": "books", "units": 3, "revenue": 45.00},
    {"date": "2026-12-01", "category": "games", "units": 2, "revenue": 80.00},
    {"date": "2026-12-02", "category": "books", "units": 1, "revenue": 15.00},
)
USAGE = (
    {"service": "api", "requests": 1200},
    {"service": "worker", "requests": 340},
)


def build_report():
    by_category = {}
    for row in SALES:
        group = by_category.setdefault(row["category"], {"units": 0, "revenue": 0.0})
        group["units"] += row["units"]
        group["revenue"] = round(group["revenue"] + row["revenue"], 2)
    return {
        "report": "daily-summary",
        "period": {"start": "2026-12-01", "end": "2026-12-02"},
        "sales": {
            "order_count": len(SALES),
            "units": sum(row["units"] for row in SALES),
            "revenue": round(sum(row["revenue"] for row in SALES), 2),
            "by_category": {key: by_category[key] for key in sorted(by_category)},
        },
        "usage": {
            "total_requests": sum(row["requests"] for row in USAGE),
            "by_service": {row["service"]: row["requests"] for row in sorted(USAGE, key=lambda x: x["service"])},
        },
    }


def render_csv(report):
    output = io.StringIO(newline="")
    writer = csv.writer(output, lineterminator="\n")
    writer.writerow(("section", "name", "metric", "value"))
    writer.writerow(("sales", "all", "order_count", report["sales"]["order_count"]))
    writer.writerow(("sales", "all", "units", report["sales"]["units"]))
    writer.writerow(("sales", "all", "revenue", f"{report['sales']['revenue']:.2f}"))
    for name, values in report["sales"]["by_category"].items():
        writer.writerow(("sales_category", name, "units", values["units"]))
        writer.writerow(("sales_category", name, "revenue", f"{values['revenue']:.2f}"))
    writer.writerow(("usage", "all", "total_requests", report["usage"]["total_requests"]))
    for name, value in report["usage"]["by_service"].items():
        writer.writerow(("usage_service", name, "requests", value))
    return output.getvalue()


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dry-run", action="store_true", help="render selected report(s) to stdout without writing files")
    parser.add_argument("--format", choices=("json", "csv", "both"), default="json")
    args = parser.parse_args(argv)
    report = build_report()
    outputs = {}
    if args.format in ("json", "both"):
        outputs["report.json"] = json.dumps(report, indent=2, sort_keys=True) + "\n"
    if args.format in ("csv", "both"):
        outputs["report.csv"] = render_csv(report)
    output_dir = os.environ.get("OUTPUT_DIR")
    if output_dir and not args.dry_run:
        try:
            destination = Path(output_dir)
            destination.mkdir(parents=True, exist_ok=True)
            for name, content in outputs.items():
                (destination / name).write_text(content, encoding="utf-8")
        except OSError as exc:
            print(f"reportclock: cannot write output: {exc}", file=sys.stderr)
            return 1
        print(json.dumps({"status": "written", "files": sorted(outputs), "output_dir": str(destination)}))
    else:
        for name, content in outputs.items():
            if len(outputs) > 1:
                print(f"--- {name} ---")
            sys.stdout.write(content)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
