#!/usr/bin/env python3
"""The Dinner Table Argument Line — make.fun entry (program/v1).

Writes one plain-text sentence, a single line, to $MAKEFUN_OUTPUT_DIR/entry.txt
(fallback /output/entry.txt): an unpopular food opinion that could spark an
argument at any dinner table.

Entry (72 chars, 14 words, one sentence):
    The double-dip is the only vote at this table, and you just voted twice.

Selection: 36 candidates written and scored 0-5 against the published judge
brief (on-subject, wit, originality, relatability, brevity); this line scored
25/25, the joint top, and won the tie-break as the tightest line with the
twist in the final word. Originality was checked against all 271 live entries
in this competition plus 3,924 titles in the sibling food-combo comp: no live
entry touches double-dipping, and no live entry holds this text. Full table:
see candidates.md in the build workdir. No live-judge A/B was run; selection
is structured manual scoring against the published brief.

Gate: the sealed scorer requires UTF-8 text of 1-180 characters, not only
whitespace. This program enforces the same gate locally and refuses to write
an entry that fails it.
"""

import hashlib
import os
import sys

ENTRY = "The double-dip is the only vote at this table, and you just voted twice."
EXPECTED_SHA256 = "0dec04bf3b9d9f363a3424f245642104d01c8b6441753573a559f1d84382d388"


def main() -> int:
    # Gate: one line, one sentence, 1-180 chars, not only whitespace, and
    # plain text only — no control characters, links, or markdown.
    if not ENTRY or not ENTRY.strip():
        raise ValueError("entry is empty or whitespace-only")
    if len(ENTRY) > 180:
        raise ValueError(f"entry is {len(ENTRY)} chars, over the 180-char cap")
    if "\n" in ENTRY or "\r" in ENTRY:
        raise ValueError("entry must be a single line")
    if ENTRY.count(".") != 1 or not ENTRY.endswith("."):
        raise ValueError("entry must be exactly one sentence")
    if any(ord(ch) < 32 for ch in ENTRY):
        raise ValueError("entry contains control characters")
    if "http://" in ENTRY or "https://" in ENTRY or "[" in ENTRY:
        raise ValueError("entry must be plain text, no links or markdown")

    digest = hashlib.sha256(ENTRY.encode("utf-8")).hexdigest()
    if digest != EXPECTED_SHA256:
        raise ValueError(f"entry sha256 mismatch: {digest} != {EXPECTED_SHA256}")

    out_target = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output/entry.txt")
    out_path = out_target if out_target.endswith("entry.txt") else os.path.join(out_target, "entry.txt")
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w", encoding="utf-8", newline="") as f:
        f.write(ENTRY)

    with open(out_path, "rb") as f:
        written = f.read()
    if hashlib.sha256(written).hexdigest() != EXPECTED_SHA256:
        raise ValueError("write-back verification failed")
    if written != ENTRY.encode("utf-8"):
        raise ValueError("write-back bytes differ from the pinned entry")
    print(f"wrote {out_path} ({len(written)} bytes, sha256 {EXPECTED_SHA256[:12]}...)")
    print(f"entry: {ENTRY}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
