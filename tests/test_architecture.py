"""The C4 model (docs/architecture/workspace.dsl) must match the code (ADR 0001).

- every path in a component's "code" property exists;
- every Python module of collector/, web/ and desktop/ belongs to exactly one component;
- the generated diagrams page lists every view of the model.
Validating the DSL itself and regenerating the diagrams needs Java and the Structurizr CLI: CI does it
(.github/workflows/ci.yml, job architecture); locally run scripts/c4_export.sh.
"""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ARCH = ROOT / "docs" / "architecture"
NOT_COMPONENTS = {"__init__.py", "version.py"}


def code_paths() -> list[str]:
    dsl = (ARCH / "workspace.dsl").read_text(encoding="utf-8")
    paths: list[str] = []
    for value in re.findall(r'"code"\s+"([^"]+)"', dsl):
        paths += [p.strip() for p in value.split(",") if p.strip()]
    return paths


class ArchitectureMatchesCode(unittest.TestCase):
    def test_component_code_exists(self):
        paths = code_paths()
        self.assertGreater(len(paths), 30)
        missing = [p for p in paths if not (ROOT / p).exists()]
        self.assertEqual(missing, [], "workspace.dsl points at code that does not exist")

    def test_every_module_is_in_one_component(self):
        paths = code_paths()
        for package in ("collector", "web", "desktop"):
            for module in sorted((ROOT / package).rglob("*.py")):
                if module.name in NOT_COMPONENTS:
                    continue
                rel = module.relative_to(ROOT).as_posix()
                self.assertEqual(paths.count(rel), 1,
                                 f"{rel} must be in exactly one component of docs/architecture/workspace.dsl")

    def test_adrs_are_numbered(self):
        names = sorted(p.name for p in (ARCH / "adr").glob("*.md"))
        self.assertTrue(names)
        for i, name in enumerate(names, 1):
            self.assertTrue(name.startswith(f"{i:04d}-"), name)

    def test_diagram_page_has_every_view(self):
        dsl = (ARCH / "workspace.dsl").read_text(encoding="utf-8")
        keys = re.findall(r'^\s*(?:systemContext|container|component|deployment)\s+[^"\n]*?(?:"[^"]*"\s+)?"(\w+)"[\s"{]',
                          dsl, re.M)
        self.assertEqual(len(keys), 8)
        page = (ARCH / "diagrams" / "README.md").read_text(encoding="utf-8")
        for key in keys:
            self.assertTrue((ARCH / "diagrams" / f"{key}.mmd").exists(), key)
        self.assertEqual(page.count("```mermaid"), len(keys))


if __name__ == "__main__":
    unittest.main()
