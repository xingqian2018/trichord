"""Read each arm's setting text from the experiment_arms.html board, so the monitoring pages show it on hover.

The board keeps the settings as JavaScript literals (``const GROUPS = [...]`` and ``const ARMS = [...]``); node evaluates
those two declarations and returns the fields as JSON.
"""

import json
import re
import subprocess
from pathlib import Path

BOARD = Path(__file__).parent.parent / "experiment_arms.html"
DECLARATION = re.compile(r"^const (GROUPS|ARMS) = \[$")


def board_declarations(text: str) -> str:
    lines = text.split("\n")
    chunks = []
    for start, line in enumerate(lines):
        if DECLARATION.match(line):
            end = next(index for index in range(start + 1, len(lines)) if lines[index] == "];")
            chunks.append("\n".join(lines[start : end + 1]))
    if len(chunks) != 2:
        raise ValueError(f"{BOARD.name}: expected GROUPS and ARMS declarations, found {len(chunks)}")
    return "\n".join(chunks)


def load_arm_settings() -> tuple[dict[str, str], dict[str, str]]:
    script = board_declarations(BOARD.read_text()) + (
        "\nconsole.log(JSON.stringify({"
        "groups: GROUPS.map((g) => [g.id, g.desc || '']),"
        "arms: ARMS.map((a) => [a.id, [a.lr ? `lr ${a.lr}` : '', a.lrRel || ''].filter(Boolean).join(' · ')])"
        "}));"
    )
    result = subprocess.run(["node", "-e", script], check=True, capture_output=True, text=True)
    parsed = json.loads(result.stdout)
    return dict(parsed["arms"]), dict(parsed["groups"])


if __name__ == "__main__":
    arms, groups = load_arm_settings()
    for name, text in groups.items():
        print(f"{name}: {text}")
    for name, text in arms.items():
        print(f"  {name}: {text}")
