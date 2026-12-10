#!/usr/bin/env python3
"""Sauvage at Home: One DIY Recipe — make.fun entry.

Writes one short DIY recipe recreating the Dior Sauvage scent at home
from its public notes (Calabrian bergamot top; Sichuan pepper, lavender
and star anise heart; ambroxan and vanilla base) to
$MAKEFUN_OUTPUT_DIR/entry.txt, or /output/entry.txt when unset.

Candidate selection: four complete candidate recipes (785-844 chars,
each with measurable proportions summing coherently, mixing order,
maceration, dilution to a stated final concentration, and all four
safety notes) were scored with the local pre-submit judge filter
(~/workspace/makefun/judge/judge_text.py) using the bounty's published
judge criteria verbatim and in order, --max-chars 1000, --pairwise.
Ollama was down, so the heuristic fallback scored all four 76/100 and
recommended candidate 1 (804 chars); that recommended winner ships
unchanged. Judge output: ~/workspace/makefun/judge/judge-sauvage-20261210.txt

Gate: /output/entry.txt must be UTF-8 text of 1-1000 characters, not
only whitespace. This program checks that plus on-subject terms before
writing, then reads the file back and verifies it.
"""

import os
import sys
from pathlib import Path

ENTRY = (
    "Sauvage-inspired DIY (original, not the commercial formula), 5 ml "
    "concentrate: Calabrian bergamot FCF oil 2.0 ml (bright top), lavender "
    "oil 1.2 ml, Sichuan pepper oil 0.3 ml and star anise oil 0.15 ml "
    "(peppered aromatic heart), ambroxan 10% solution 1.0 ml and vanilla "
    "absolute 0.35 ml (warm woody base). Mix base first in a glass vial: "
    "ambroxan and vanilla, stir; add lavender, pepper, then anise; finish "
    "with bergamot so the citrus stays fresh. Cap and macerate 7 days in "
    "the dark, shaking daily. Dilute all 5 ml in 25 ml perfumer's alcohol "
    "for 30 ml at about 17% concentration, then rest 14 more days before "
    "bottling. Safety: patch test on inner elbow and wait 24 hours; "
    "alcohol is flammable, keep from flames and sparks; mix with "
    "ventilation; store sealed, upright, cool and dark, away from children."
)

REQUIRED = (
    "bergamot",
    "sichuan pepper",
    "lavender",
    "star anise",
    "ambroxan",
    "vanilla",
    "macerate",
    "patch test",
    "flammable",
    "ventilation",
    "store",
)


def check(text: str) -> None:
    """Raise ValueError if text would fail the gate or drift off-subject."""
    if not text.strip():
        raise ValueError("entry is blank")
    if not 1 <= len(text) <= 1000:
        raise ValueError(f"entry is {len(text)} chars, gate allows 1-1000")
    text.encode("utf-8")  # raises if not encodable as UTF-8
    if text != text.strip():
        raise ValueError("entry has leading/trailing whitespace")
    if any(ord(char) < 32 or ord(char) == 127 for char in text):
        raise ValueError("entry contains control characters")
    lowered = text.lower()
    missing = [term for term in REQUIRED if term not in lowered]
    if missing:
        raise ValueError(f"entry missing required terms: {', '.join(missing)}")
    # Guard the recipe's arithmetic, not just its vocabulary: the six
    # ingredient amounts must be present as written and sum to the stated
    # 5 ml concentrate, and 5 ml in 25 ml alcohol must really give the
    # stated 30 ml at about 17% (5/30 = 16.7%). A future wording tweak
    # that breaks the proportions now fails here instead of reaching a
    # judge with incoherent numbers.
    amounts = ("2.0 ml", "1.2 ml", "0.3 ml", "0.15 ml", "1.0 ml", "0.35 ml")
    absent = [amount for amount in amounts if amount not in lowered]
    if absent:
        raise ValueError(f"entry missing ingredient amounts: {', '.join(absent)}")
    total = sum(float(amount.removesuffix(" ml")) for amount in amounts)
    if abs(total - 5.0) > 1e-9:
        raise ValueError(f"ingredient amounts sum to {total} ml, not 5.0 ml")
    for phrase in ("5 ml in 25 ml", "30 ml", "17%", "mix base first",
                   "macerate 7 days", "rest 14 more days",
                   "sealed, upright, cool and dark"):
        if phrase not in lowered:
            raise ValueError(f"entry missing recipe specific: {phrase!r}")
    if round(5.0 / (5.0 + 25.0) * 100) != 17:
        raise ValueError("dilution math does not give about 17%")


def main() -> int:
    check(ENTRY)
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / "entry.txt"
    out_path.write_text(ENTRY, encoding="utf-8")

    read_back = out_path.read_text(encoding="utf-8")
    check(read_back)
    if read_back != ENTRY:
        raise ValueError("read-back does not match entry text")

    print(read_back)
    print(f"({len(read_back)} chars, written to {out_path})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
