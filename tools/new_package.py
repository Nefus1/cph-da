#!/usr/bin/env python3
"""Create a standalone Docassemble package in an empty directory or worktree."""

import argparse
import json
from pathlib import Path
import re


def create_package(destination, name, title):
    if not re.fullmatch(r"cph[a-z][a-z0-9]*", name) or name == "cphda":
        raise ValueError("Choose a lowercase cph name like cphintake, excluding cphda")
    if not title.strip() or not title.isprintable() or "${" in title or "<%" in title:
        raise ValueError("Use a plain, single-line title")
    destination.mkdir(parents=True, exist_ok=True)
    if any(p.name != ".git" for p in destination.iterdir()):
        raise ValueError(f"Expected an empty destination at {destination}")

    package = f"docassemble.{name}"
    root = destination / "docassemble" / name
    questions = root / "data" / "questions"
    questions.mkdir(parents=True)
    (root / "__init__.py").write_text("", encoding="utf-8")
    (destination / "pyproject.toml").write_text(f"""\
[build-system]
requires = ["setuptools>=65"]
build-backend = "setuptools.build_meta"

[project]
name = "{package}"
version = "0.1.0"
readme = "README.md"

[tool.setuptools]
include-package-data = false
packages = ["{package}"]

[tool.setuptools.package-data]
"{package}" = ["data/questions/*.yml", "data/templates/*", "data/static/*", "data/sources/*"]
""", encoding="utf-8")
    (questions / "start.yml").write_text(f"""\
---
metadata:
  title: {json.dumps(title, ensure_ascii=False)}
---
id: draft
mandatory: True
question: This interview is in development
subquestion: |
  This draft does not collect information or generate a document.
buttons:
  - Exit: exit
""", encoding="utf-8")
    (destination / ".gitignore").write_text(
        "__pycache__/\n*.egg-info/\nbuild/\ndist/\n.venv/\n.env\n~$*.docx\n", encoding="utf-8"
    )
    (destination / "README.md").write_text(f"""\
# {title}

The interview ID is `{package}:start.yml`. Open `/start/{name}/start`
on a test server after installation.

Replace the draft screen in `docassemble/{name}/data/questions/start.yml`.
Keep templates in `data/templates/`, static files in `data/static/` and
sample data in `data/sources/` inside the package. Add scenario tests with
fictional data and verify the output before listing the interview in the hub.
""", encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path)
    parser.add_argument("name", help="Unique package suffix, e.g. cphintake")
    parser.add_argument("title")
    args = parser.parse_args()
    try:
        create_package(args.destination, args.name, args.title)
    except (OSError, ValueError) as error:
        parser.error(str(error))
