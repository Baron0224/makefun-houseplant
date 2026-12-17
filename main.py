#!/usr/bin/env python3
"""A thirsty houseplant settles its affairs by text message.

Competition shape
-----------------
The scorer expects a tiny program that drops one UTF-8 line
into ``output/entry.txt`` (or ``/output/entry.txt`` when the
harness mounts that directory). The line has to read like a
text the plant itself would send after seven days with no
water, and the gate accepts between 1 and 160 characters.

How the winning line was chosen
-------------------------------
Five tests were applied to every candidate, in this order:

1. Subject lock. The sender must unmistakably be a houseplant
   and the neglect must be a full week. A generic complaint
   about being thirsty fails here no matter how neat it sounds.
2. Immediate laugh. The humour has to land on a first skim,
   without the reader pausing to decode a metaphor.
3. Plant-centred voice. Guilt, wounded dignity, dry sarcasm
   and quiet menace all qualify, provided the attitude could
   only come from something rooted in a pot.
4. Causality from the drought. The joke should be something
   the dry week *caused*, not a quip that would work after
   any bad afternoon.
5. Economy with a late punch. Short is good, but the real
   requirement is that the funniest word arrives last, so
   nothing after it can dilute the effect.

Three drafts survived the first pass and were scored against
that list:

Draft A threatened revenge once the plant recovered its
strength. It satisfied the voice and causality tests, yet
the menace stayed abstract: "remember this" promises a
payoff the line never shows, and the closing clause merely
repeats the opening mood. It lost on tests 2 and 5.

Draft B recruited the cactus as a witness who had already
condemned the owner. The neglect is clear and the guilt
arrives by proxy, which covers tests 1 and 4, but the
funniest judgement belongs to a second character, so the
plant's own voice fades and the ending reports a verdict
instead of delivering one. It lost on tests 2, 3 and 5.

Draft C -- the submitted line -- opens with the calendar
fact, "Day 7 without water.", then reveals that the plant
has spent the drought drafting a will. Estate planning is
exactly what a dignified organism does when it expects to
die (tests 1, 3 and 4), the single concrete asset, "the
good pot", keeps the abstraction grounded (test 5), and
the beneficiary is saved for the final word, "fern", so
the disinheritance of the owner lands as the punchline
(test 2). At 73 characters and 15 words it also leaves
plenty of headroom under the 160-character ceiling, which
keeps the gate risk at zero.

The constants and the ``validate`` helper below exist to
freeze that editorial decision in code: if a future edit
softens the opening, swaps the beneficiary, or pads the
word count, the program refuses to write anything at all.
"""

import os

# --- Gate contract, named once so every check reads plainly ---
MIN_CHARS = 1
MAX_CHARS = 160
EXPECTED_WORDS = 15
EXPECTED_SENTENCE_BREAKS = 1
REQUIRED_OPENING = "Day 7 without water."
REQUIRED_BEATS = ("written my will", "good pot")
REQUIRED_ENDING = "the fern."
DIR_MODE = 0o755
FILE_MODE = 0o644

ENTRY = "Day 7 without water. I've written my will: the good pot goes to the fern."


def validate(text):
    """Check *text* against the gate and the editorial locks.

    Returns the exact UTF-8 payload that may be written to
    disk. Raising ``AssertionError`` here is deliberate: a
    line that fails any check must never reach the output
    file, because the scorer reads the file, not our intent.
    """
    if not isinstance(text, str):
        raise TypeError("entry must be a string")
    length = len(text)
    assert MIN_CHARS <= length <= MAX_CHARS, length
    assert "\n" not in text and "\r" not in text, repr(text)
    assert text == text.strip() and text.strip(), repr(text)
    payload = text.encode("utf-8")
    assert payload.decode("utf-8") == text
    # Subject lock: the dry week is stated before anything else.
    assert text.startswith(REQUIRED_OPENING), text
    # The two beats that carry the joke must both survive.
    for beat in REQUIRED_BEATS:
        assert beat in text, beat
    # Punchline lock: the fern inherits, and nothing follows it.
    assert text.endswith(REQUIRED_ENDING), text
    # Colon lock (criterion 5): the single colon is the hinge
    # between the will announcement and its one bequest; a
    # second colon, or moving it, would split the punchline.
    assert text.count(":") == 1, text
    assert text.index(":") > text.index("written my will"), text
    assert text.index(":") < text.index("good pot"), text
    # Economy lock: word count and sentence shape stay frozen.
    words = text.split()
    assert len(words) == EXPECTED_WORDS, words
    assert text.count(". ") == EXPECTED_SENTENCE_BREAKS, text
    assert words[-1] == "fern.", words[-1]
    return payload


def _chmod_quietly(path, mode):
    """Apply *mode* when the filesystem allows it, else move on.

    Permission tightening is part of the submission contract
    (directories 0755, the entry file 0644), but a read-only
    mount in a sandbox should not mask a content failure, so
    OS errors here are swallowed and content checks still run.
    """
    try:
        os.chmod(path, mode)
    except OSError:
        pass


def write_entry(payload):
    """Persist *payload* atomically and prove what landed.

    The bytes go to a sibling temporary file first, receive
    their final permissions there, and are then renamed over
    the destination, so a reader can never observe a half-
    written entry. Afterwards the file is read back and the
    decoded text is validated a second time, which closes
    the loop between what we meant to write and what the
    scorer will actually see.
    """
    out_dir = "/output" if os.path.isdir("/output") else "output"
    os.makedirs(out_dir, exist_ok=True)
    _chmod_quietly(out_dir, DIR_MODE)
    final_path = os.path.join(out_dir, "entry.txt")
    tmp_path = final_path + ".tmp"
    with open(tmp_path, "wb") as handle:
        handle.write(payload)
    _chmod_quietly(tmp_path, FILE_MODE)
    os.replace(tmp_path, final_path)
    _chmod_quietly(final_path, FILE_MODE)
    with open(final_path, "rb") as handle:
        landed = handle.read()
    assert landed == payload, landed
    # Second validation pass, on the bytes read back from disk.
    validate(landed.decode("utf-8"))
    return final_path


def main():
    payload = validate(ENTRY)
    written_to = write_entry(payload)
    print(f"wrote {written_to} ({len(ENTRY)} chars)")


if __name__ == "__main__":
    main()
