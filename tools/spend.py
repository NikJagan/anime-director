"""Record the director's approval for one paid run, and use it once.

An approval covers these exact files, one service and a top cost. Change a file and it no longer counts.
This is a guard against accidents. The hard limits are the spending cap and the key at the provider.
"""
import math
import argparse
import datetime
from pathlib import Path
import sys

import records
import studio


def now():
    return datetime.datetime.now().astimezone().isoformat(timespec="seconds")


def log(files):
    return Path(files[0]).resolve().parent / "approvals.json"


def read(files):
    return records.read(log(files), [])


def approve(files, service, top_cost, unit, words, expected=None):
    if not words.strip():
        raise ValueError("Copy the director's own words. An agent can't approve a paid run.")
    if not service.strip() or not unit.strip() or not math.isfinite(top_cost) or top_cost <= 0:
        raise ValueError("Give the most this run may cost.")
    digest = studio.stamp(files)
    if expected and digest != expected:
        raise ValueError("Files changed since review. No new authorization or charge.")
    with records.change(log(files), []) as items:
        items.append({"digest": digest, "service": service, "top_cost": top_cost, "unit": unit,
                      "words": words, "at": now(), "used": None})
    return digest


def use(files, service, cost, unit, expected=None):
    """Spend one approval. Call this just before the paid request. It is used up even if the request then fails."""
    digest = studio.stamp(files)
    if expected and digest != expected:
        raise ValueError("Files changed since review. No new authorization or charge.")
    if log(files).is_file():
        with records.change(log(files), []) as items:  # Two runs can't both take the same yes.
            for item in items:
                if (item["digest"], item["service"], item["unit"], item["used"]) == (digest, service, unit, None) and 0 < cost <= item["top_cost"]:
                    item["used"] = {"at": now(), "expected_cost": cost}
                    return item
    raise ValueError(f"No unused approval for this exact {service} run at {cost} {unit}. Show the director the files and "
                     "the cost, then record their yes with: python tools/spend.py approve")


def total(film):
    """What the approvals under a film add up to, and what the service reported where it told us."""
    used, waiting, reported = {}, {}, {}
    for path in sorted(Path(film).rglob("approvals.json")):
        for item in records.read(path, []):
            name = item["service"], item["unit"]
            if item["used"]:
                used.setdefault(name, []).append(item["used"]["expected_cost"])
            else:
                waiting.setdefault(name, []).append(item["top_cost"])
    for path in sorted(Path(film).rglob("handoff.json")):
        item = records.read(path, {})
        if type(item.get("creditsConsumed")) in (int, float):
            reported.setdefault((item["service"], "credits"), []).append(item["creditsConsumed"])
    lines = []
    for name in sorted({*used, *waiting}):
        line = f"{name[0]}: {len(used.get(name, []))} runs, expected {sum(used.get(name, [])):g} {name[1]}"
        if name in reported:
            line += f", {sum(reported[name]):g} reported for {len(reported[name])} of them"
        if name in waiting:
            line += f". {len(waiting[name])} more approved and not used, up to {sum(waiting[name]):g}"
        lines.append(line)
    return "\n".join(lines + ["Only runs that went through this toolkit are counted. Your bill is with the service."]) if lines else "No paid runs on record."


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    command = parser.add_subparsers(dest="command", required=True)
    item = command.add_parser("approve", help="Record the director's yes for one run")
    item.add_argument("files", nargs="+", help="Everything that will be sent, in order: prompt, settings, pictures")
    item.add_argument("--service", required=True, help="For example openai or kling")
    item.add_argument("--top-cost", type=float, required=True)
    item.add_argument("--unit", required=True, help="For example USD or credits")
    item.add_argument("--words", required=True, help="The director's own words")
    command.add_parser("show", help="List approvals beside these files").add_argument("files", nargs="+")
    command.add_parser("total", help="Add up everything on record for a film").add_argument("film", help="The film folder")
    args = parser.parse_args()
    if args.command == "approve":
        print("Approved once: " + approve(args.files, args.service, args.top_cost, args.unit, args.words)[:12])
    elif args.command == "total":
        if not Path(args.film).is_dir():
            raise ValueError("There is no folder " + args.film)
        print(total(args.film))
    else:
        digest = studio.stamp(args.files)
        for item in read(args.files):
            state = "used" if item["used"] else "ready" if item["digest"] == digest else "files changed"
            print(f"{state}: {item['service']}, up to {item['top_cost']} {item['unit']}, {item['at']}")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        main()
    except (OSError, ValueError, KeyError) as error:
        sys.exit(str(error))
