#!/usr/bin/env python3
"""Best AI Shorts Formula - Lock Hook, Caption & Retention.

Gate: /output/entry.txt (and ./entry.txt) must be 1-280 chars.
The brief asks for a full repeatable formula (hook template, caption
system, second-by-second retention beats, toolchain+settings) applied
beat-by-beat to the example Short, plus series carry-over. 280 chars
forces telegraphic compression: labelled locks, timestamps as beat
anchors, symbols instead of connectives. We generate many candidates,
score each on coverage of every brief element, and ship the best
valid one. Deterministic, stdlib only.
"""
import os

# Coverage groups: each must appear for a complete formula.
GROUPS = {
    "hook_label": ["HOOK"],
    "opening_frame": ["alarm", "06:00"],
    "first_line": ["slept", "I slept"],
    "open_loop": ["loop"],
    "caption_system": ["word-by-word", "word"],
    "font_place": ["Anton", "px"],
    "highlight": ["hl", "yellow"],
    "beat_0200": ["02:00"],
    "beat_0330": ["03:30"],
    "beat_0500": ["05:00"],
    "failure": ["FAIL", "wrong", "fail"],
    "balance_reveal": ["balance"],
    "tomorrow_q": ["Tomorrow", "tomorrow"],
    "toolchain": ["CapCut"],
    "settings": ["9:16"],
    "series": ["SERIES", "daily", "series"],
    "rehook": ["rehook", "re-hook"],
    "payoff_loopback": ["28-30", "loop:"],
    "center_place": ["center"],
    "voice_speed": ["1.1x"],
    "script_step": ["script"],
    "autocap": ["auto-cap", "caps"],
    "acts_named": ["claim"],
    "fix_beat": ["fix"],
    "frame_word": ["frame", "VO"],
    "beat_ranges": ["13-18"],
    "explicit_wbw": ["word-by-word"],
    "tools_label": ["MAKE:", "TOOLS:"],
    "balance_up": ["balance up", "wallet moved", "wallet up"],
    "hook_seconds": ["0-2s"],
    "acts_named2": ["swap"],
    "acts_named3": ["stake"],
}

# v2: combinatorial assembly. v1's dense drafts overflowed 280 and the
# only valid one was generic, so each lock becomes a slot of tight
# fragment variants; every combination is scored and the best valid
# (<=280) assembly ships. Thousands of candidates, fully deterministic.
HOOKS = [
    "HOOK0-2s:06:00alarm+balance up;'I slept,AI farmed.'loop:how much/broke?",
    "HOOK0-2:06:00alarm+balance;'I slept,AI farmed'loop:how much?",
    "HOOK0-2s frame:06:00alarm,wallet moved;VO'I slept.AI farmed.'loop:profit?",
    "HOOK(0-2s)[06:00alarm|balance up]'I slept,AI farmed.'open loop:how much?",
    "HOOK0-2s:06:00alarm+balance up;'I slept,AI farmed.'loop:how much?",
]
CAPS = [
    "CAP:word-by-word Anton64px center-low,hl yellow=nos,red=risk.",
    "CAP word-by-word Anton64 low-center,hl=yellow#s/red=risk.",
    "CAP word-by-word Anton64 low,hl=yellow#s/red=risk.",
    "CAP:1word/beat Anton64 low-center,hl=yellow#s,red=fail.",
    "CAP:word-by-word Anton64 center-low,hl=yellow#s/red=risk.",
]
BEATS = [
    "BEATS:02:00claim,03:30swap,05:00stake,FAIL@15s rehook,fix,balance@25s,'Tomorrow:2x?'28-30s",
    "BEATS2-13:02:00claim/03:30swap/05:00stake;13-18FAIL rehook;18-24fix;24-28balance;28-30Tomorrow2x?",
    "BEATS:02:00claim>03:30swap>05:00stake>FAIL@15 rehook>fix>balance@25>Tomorrow2x?@28-30",
    "BEATS2-13:02:00/03:30/05:00acts;13-18FAIL rehook;18-24fix;24-28balance;28-30loop Tomorrow?",
    "BEATS:02:00claim>03:30swap>05:00stake>FAIL@15s rehook>fix>balance@25s>28-30'Tomorrow:2x?'",
    "BEATS2-13:02:00claim/03:30swap/05:00stake,13-18FAIL rehook,fix,24-28balance,28-30Tomorrow2x?",
    "BEATS:02:00claim/03:30swap/05:00stake;13-18FAIL rehook>fix;24-28balance;28-30'Tomorrow2x?'",
]
TOOLS = [
    "MAKE:GPT script>ElevenLabs1.1x>Runway9:16>CapCut auto-cap.",
    "TOOLS:GPT>ElevenLabs1.1x>Runway9:16>CapCut.",
    "GPT>ElevenLabs1.1x>Runway9:16>CapCut.",
    "MAKE:GPT>ElevenLabs VO1.1x>Runway9:16>CapCut caps.",
    "MAKE:GPT>ElevenLabs1.1x>Runway9:16>CapCut.",
]
SERIES = [
    "SERIES:locks fixed,swap nos+fail daily.",
    "Daily:same locks,new#s/fail.",
    "SERIES:reuse locks daily,swap#s/fail.",
    "Repeat daily:locks fixed,#s/fail swap.",
    "SERIES:locks fixed,swap#s/fail daily.",
]
CANDIDATES = [
    " ".join(parts)
    for parts in __import__("itertools").product(HOOKS, CAPS, BEATS, TOOLS, SERIES)
]


def score(text):
    if not (1 <= len(text) <= 280) or not text.strip():
        return -10**9
    if any(ord(c) > 127 for c in text):
        return -10**9
    s = 0
    for opts in GROUPS.values():
        if any(o in text for o in opts):
            s += 10
    # density: reward using the budget, penalise filler words
    s += len(text) / 100.0
    for filler in (" the ", " and ", " with ", " that ", " this "):
        s -= text.lower().count(filler) * 0.5
    # numbers/timestamps signal a real beat map
    s += sum(ch.isdigit() for ch in text) * 0.15
    return s


def main():
    ranked = sorted(CANDIDATES, key=score, reverse=True)
    best = ranked[0]
    assert 1 <= len(best) <= 280, len(best)
    with open("entry.txt", "w", encoding="ascii") as f:
        f.write(best)
    try:
        os.makedirs("/output", exist_ok=True)
        with open("/output/entry.txt", "w", encoding="ascii") as f:
            f.write(best)
    except OSError:
        pass
    valid = [c for c in CANDIDATES if 1 <= len(c) <= 280]
    print(f"candidates={len(CANDIDATES)} valid={len(valid)} "
          f"best_len={len(best)} score={score(best):.2f}")
    for c in ranked[:5]:
        print(f"  {len(c):3d} {score(c):7.2f} {c[:70]}...")
    print(best)


if __name__ == "__main__":
    main()
