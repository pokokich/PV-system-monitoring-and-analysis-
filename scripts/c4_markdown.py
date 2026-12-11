"""Write docs/architecture/diagrams/README.md: every generated Mermaid view in one page GitHub renders.

Called by scripts/c4_export.sh after the Structurizr export; the order follows the C4 levels.
"""
from __future__ import annotations

from pathlib import Path

DIR = Path(__file__).resolve().parent.parent / "docs" / "architecture" / "diagrams"
VIEWS = [
    ("Context", "Level 1 · System context: who uses PV Monitor and what it talks to"),
    ("Containers", "Level 2 · Containers: the running parts and where the data lives"),
    ("WebComponents", "Level 3 · Components of the dashboard web app"),
    ("CollectorComponents", "Level 3 · Components of the collector"),
    ("GuardComponents", "Level 3 · Components of the guard"),
    ("UIComponents", "Level 3 · Components of the dashboard UI"),
    ("DesktopDeployment", "Deployment · Option A: desktop app"),
    ("DockerDeployment", "Deployment · Option B: Docker Compose"),
]


def build() -> str:
    parts = [
        "# PV Monitor C4 diagrams",
        "Generated from [`../workspace.dsl`](../workspace.dsl) by `scripts/c4_export.sh`. Do not edit by hand.",
    ]
    for key, title in VIEWS:
        body = (DIR / f"{key}.mmd").read_text(encoding="utf-8").strip()
        parts.append(f"## {title}\n\n```mermaid\n{body}\n```")
    return "\n\n".join(parts) + "\n"


if __name__ == "__main__":
    (DIR / "README.md").write_text(build(), encoding="utf-8")
