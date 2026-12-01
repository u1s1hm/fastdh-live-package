#!/usr/bin/env python3
"""Read-only nonempty-line indexer for FastDH scripts and optional Prologue; stdlib only."""
import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

NOTE = re.compile(
    r"^(?:\[Configuration(?: note)?\s*\|\s*(U\d+)\s+end\]"
    r"|[【\[]配置说明\s*[｜|]\s*(U\d+)\s*结束[】\]])",
    re.IGNORECASE,
)
SUSPECT_NOTE = re.compile(r"^(?:\[Configuration|[【\[]配置说明)", re.IGNORECASE)
METADATA = re.compile(r"^(?:#{1,6}\s|[-*+]\s|\d+[.)]\s|\||```|video_template(?:_|:)|media_key:)")
EMOTION_INLINE = re.compile(
    r"(?:^\[(?:natural|non|neutral|happy|sad|angry|fearful|disgust|surprised)\](?:\s|$)"
    r"|\s\[(?:natural|non|neutral|happy|sad|angry|fearful|disgust|surprised)\]$"
    r"|\[emotion\s*:)",
    re.IGNORECASE,
)


def compute_source_hash(lines):
    """Exact FastDH console source_hash: SHA-256 of stripped nonempty lines joined by LF."""
    return hashlib.sha256("\n".join(lines).encode("utf-8")).hexdigest()


def index_script(text, prologue=False):
    raw_lines = [
        (physical, value.strip())
        for physical, value in enumerate(text.lstrip("\ufeff").splitlines(), 1)
        if value.strip()
    ]
    sections, errors, seen = [], [], set()
    spoken_lines_detail = []
    start = 1

    if not raw_lines:
        errors.append("Script is empty.")

    if prologue:
        for number, (physical, value) in enumerate(raw_lines, 1):
            if NOTE.match(value) or SUSPECT_NOTE.match(value):
                errors.append(f"Configuration note is not allowed in Prologue at nonempty line {number}.")
            elif METADATA.match(value):
                errors.append(f"Metadata/list markup inside Prologue at nonempty line {number}.")
            elif EMOTION_INLINE.search(value):
                errors.append(f"Inline emotion tag inside Prologue at nonempty line {number}.")
            else:
                spoken_lines_detail.append({
                    "line_number": number,
                    "unit": "PROLOGUE",
                    "text": value,
                    "physical_line": physical,
                })
        return {
            "status": "ERROR" if errors else "OK",
            "mode": "prologue",
            "nonempty_lines": len(raw_lines),
            "spoken_lines": len(spoken_lines_detail),
            "configuration_notes": 0,
            "source_hash": compute_source_hash([v for _, v in raw_lines]),
            "sections": [],
            "spoken_lines_detail": spoken_lines_detail,
            "errors": errors,
        }

    pending_spoken = []
    for number, (physical, value) in enumerate(raw_lines, 1):
        match = NOTE.match(value)
        if match:
            unit = (match.group(1) or match.group(2)).upper()
            if unit in seen:
                errors.append(f"Duplicate unit {unit} at nonempty line {number}.")
            seen.add(unit)
            if number == start:
                errors.append(f"Empty spoken section {unit} at nonempty line {number}.")
            sections.append({
                "unit": unit,
                "spoken_start": start,
                "spoken_end": number - 1,
                "note_line": number,
                "spoken_lines": number - start,
                "note_physical_line": physical,
            })
            for item in pending_spoken:
                item["unit"] = unit
                spoken_lines_detail.append(item)
            pending_spoken = []
            start = number + 1
        elif SUSPECT_NOTE.match(value):
            errors.append(f"Unrecognised configuration note at nonempty line {number}.")
        elif METADATA.match(value):
            errors.append(f"Metadata/list markup inside speech at nonempty line {number}.")
        elif EMOTION_INLINE.search(value):
            errors.append(
                f"Inline emotion tag inside speech at nonempty line {number}; store emotions in Line Speech Emotions table."
            )
        else:
            pending_spoken.append({
                "line_number": number,
                "unit": None,
                "text": value,
                "physical_line": physical,
            })

    if start <= len(raw_lines):
        errors.append(f"Lines {start}-{len(raw_lines)} have no closing configuration note.")
        for item in pending_spoken:
            spoken_lines_detail.append(item)
    if raw_lines and not sections:
        errors.append("No recognised sections.")

    return {
        "status": "ERROR" if errors else "OK",
        "mode": "script",
        "nonempty_lines": len(raw_lines),
        "spoken_lines": sum(s["spoken_lines"] for s in sections),
        "configuration_notes": len(sections),
        "source_hash": compute_source_hash([v for _, v in raw_lines]),
        "sections": sections,
        "spoken_lines_detail": spoken_lines_detail,
        "errors": errors,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("script", type=Path)
    parser.add_argument("--prologue", action="store_true", help="Validate Prologue.md (pure spoken lines without notes)")
    args = parser.parse_args()
    try:
        result = index_script(args.script.read_text(encoding="utf-8-sig"), prologue=args.prologue)
    except (OSError, UnicodeError) as exc:
        print(json.dumps({"status": "ERROR", "errors": [str(exc)]}, ensure_ascii=True))
        return 2
    print(json.dumps(result, ensure_ascii=True, indent=2))
    return 0 if not result["errors"] else 1


if __name__ == "__main__":
    sys.exit(main())
