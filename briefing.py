"""Build source-linked local freight briefings from dated observations."""
from argparse import ArgumentParser
from collections import defaultdict
from datetime import date
import json
from pathlib import Path
from statistics import median
from math import isfinite
from urllib.parse import urlsplit


def aggregate(data, mode, period):
    if mode == "weekly":
        start = date.fromisoformat(period)
        if start.weekday() != 0:
            raise ValueError("weekly period must start on a Monday")
        contains = lambda day: 0 <= (day - start).days < 7
    else:
        start = date.fromisoformat(period + "-01")
        contains = lambda day: (day.year, day.month) == (start.year, start.month)
    groups = defaultdict(list)
    seen = set()
    for row in data:
        day = date.fromisoformat(row["date"])
        if not contains(day):
            continue
        metric, unit, value, source = (row[k] for k in ("metric", "unit", "value", "source"))
        url = urlsplit(source)
        if (not isinstance(metric, str) or not metric.strip() or not isinstance(unit, str)
                or not unit.strip() or type(value) not in (int, float) or not isfinite(value)
                or value < 0 or url.scheme not in ("http", "https") or not url.hostname
                or url.username or url.password or not source.isascii()
                or any(c in source for c in "<>\r\n\t ")):
            raise ValueError("invalid metric, unit, value or source")
        key = (metric, unit, day)
        if key in seen:
            raise ValueError("duplicate observation for the same metric, unit and date")
        seen.add(key)
        groups[metric, unit].append({"date": day.isoformat(), "value": value, "source": source})
    if not groups:
        raise ValueError("no observations for this period")
    summaries = []
    for (metric, unit), rows in sorted(groups.items()):
        rows.sort(key=lambda row: row["date"])
        summaries.append({"metric": metric, "unit": unit, "count": len(rows),
                          "median": median(row["value"] for row in rows), "observations": rows})
    return {"period_type": mode, "period": period, "metrics": summaries}


def markdown(report):
    def plain(text):
        return " ".join(text.split()).translate(str.maketrans({
            "<": "&lt;", ">": "&gt;", "&": "&amp;", "|": "&#124;", "`": "&#96;",
            "[": "&#91;", "]": "&#93;", "*": "&#42;", "_": "&#95;", "\\": "&#92;",
        }))

    lines = [f'# {report["period_type"].title()} logistics briefing {report["period"]}', ""]
    for metric in report["metrics"]:
        label, unit = plain(metric["metric"]), plain(metric["unit"])
        lines.extend([f"## {label}", "",
                      f'Median {metric["median"]:g} {unit} across {metric["count"]} observations.', ""])
        for row in metric["observations"]:
            lines.append(f'- {row["date"]} · {row["value"]:g} {unit} · <{row["source"]}>')
        lines.append("")
    return "\n".join(lines)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("weekly", "monthly"))
    parser.add_argument("period", help="Monday YYYY-MM-DD or YYYY-MM")
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path, help="new output directory")
    args = parser.parse_args()
    try:
        data = json.loads(args.input.read_text(encoding="utf-8"))
        report = aggregate(data, args.mode, args.period)
        md = markdown(report)
        serialized = json.dumps(report, ensure_ascii=False, indent=2) + "\n"
        args.output.mkdir()
        args.output.joinpath("briefing.md").write_text(md, encoding="utf-8")
        args.output.joinpath("briefing.json").write_text(serialized, encoding="utf-8")
    except (OSError, ValueError, TypeError, AttributeError, KeyError, OverflowError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
