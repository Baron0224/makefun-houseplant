#!/usr/bin/env python3
"""Houseplant's One-Line Complaint (prep v1).

Gate: program writes /output/entry.txt, UTF-8, 1-160 chars:
one-line text message a houseplant sends after a week
without water.

Judge criteria, in order:
1. On subject: a houseplant texting after a week of
   neglect; anything else loses to any on-subject line.
2. Laugh-out-loud on first read.
3. Plant voice: guilt, dignity, sarcasm, or menace.
4. The joke grows from the week without water.
5. Tight phrasing, punchline on the last words.

Candidates judged against the criteria:
- DRAFT A: "Day 7. I am dried, but not dead. I will
  remember this when I am strong again." Menace (3)
  and week-grown (4), but the threat is abstract and
  the last beat repeats the first (2, 5).
- DRAFT B: "Water. It's been seven days. I told the
  cactus; he called you a monster." Clear neglect (1,
  4) and guilt by proxy (3), but the cactus reporting
  the verdict is a secondhand joke (2, 5).
- DRAFT C: "Day 7 without water. I've written my will:
  the good pot goes to the fern." The week has pushed
  the plant to settle its estate (1, 4); the will is
  dignified guilt in plant terms (3), the good pot is
  one concrete specific (5), and the inheritance lands
  on the last word, the fern (2).

WINNER (73 chars): DRAFT C. A plant calmly disinheriting
its owner after seven dry days is funnier and tighter
than any threat it could make.
"""
import os

ENTRY = "Day 7 without water. I've written my will: the good pot goes to the fern."


def main():
    assert 1 <= len(ENTRY) <= 160, len(ENTRY)
    assert "\n" not in ENTRY and "\r" not in ENTRY
    assert ENTRY.strip() == ENTRY and ENTRY.strip()
    assert ENTRY.encode("utf-8").decode("utf-8") == ENTRY
    # On subject, week of neglect then estate twist (criteria 1, 4):
    assert ENTRY.startswith("Day 7 without water.")
    assert "written my will" in ENTRY and "good pot" in ENTRY
    assert ENTRY.endswith("the fern.")
    # Tightness lock (criterion 5): 15 words, two sentences,
    # punchline word last; no padding can creep in.
    assert len(ENTRY.split()) == 15, ENTRY.split()
    assert ENTRY.count(". ") == 1 and ENTRY.endswith(".")
    out_dir = "/output" if os.path.isdir("/output") else "output"
    os.makedirs(out_dir, exist_ok=True)
    try:
        os.chmod(out_dir, 0o755)
    except OSError:
        pass
    path = os.path.join(out_dir, "entry.txt")
    tmp_path = path + ".tmp"
    with open(tmp_path, "w", encoding="utf-8") as f:
        f.write(ENTRY)
    try:
        os.chmod(tmp_path, 0o644)
    except OSError:
        pass
    os.replace(tmp_path, path)
    try:
        os.chmod(path, 0o644)
    except OSError:
        pass
    with open(path, "rb") as f:
        landed = f.read()
    assert landed == ENTRY.encode("utf-8"), landed
    print(f"wrote {path} ({len(ENTRY)} chars)")


if __name__ == "__main__":
    main()
