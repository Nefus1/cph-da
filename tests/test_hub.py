from pathlib import Path
import re
import tomllib
from unittest.mock import Mock

from mako.template import Template
import pytest
import yaml

from docassemble.cphda import catalog
from tools.new_package import create_package

ROOT = Path(__file__).resolve().parents[1]
HUB = ROOT / "docassemble/cphda/data/questions/hub.yml"


def test_catalog_matches_package_snapshots():
    folders = ROOT / "templates"
    assert set(catalog.CATEGORIES) == {p.name for p in folders.iterdir() if p.is_dir()}
    paths = {e["path"] for e in catalog.TEMPLATES}
    assert paths == {p.parent.relative_to(folders).as_posix()
                     for p in folders.glob("*/*/pyproject.toml")}
    for key in ("path", "branch", "interview"):
        assert len({e[key] for e in catalog.TEMPLATES}) == len(catalog.TEMPLATES)
    packages = set()
    for entry in catalog.TEMPLATES:
        assert re.fullmatch(r"package/[a-z0-9-]+", entry["branch"])
        package, question = entry["interview"].split(":")
        assert package.startswith("docassemble.") and package != "docassemble.cphda"
        assert package not in packages
        packages.add(package)
        folder = folders / entry["path"]
        metadata = tomllib.loads((folder / "pyproject.toml").read_text())
        assert metadata["project"]["name"] == package
        questions = folder.joinpath(*package.split("."), "data", "questions")
        blocks = list(yaml.safe_load_all((questions / question).read_text()))
        assert any("metadata" in block for block in blocks)
        assert all(block.get("id") != "draft" for block in blocks)


@pytest.mark.parametrize("installed", [True, False])
def test_hub_links_only_installed_interviews(monkeypatch, installed):
    def lookup(package):
        if not installed:
            raise ModuleNotFoundError(name=package)
        for entry in catalog.TEMPLATES:
            root = ROOT.joinpath("templates", entry["path"], *package.split("."))
            if root.is_dir():
                return root
        raise AssertionError(package)

    monkeypatch.setattr(catalog, "files", lookup)
    blocks = list(yaml.safe_load_all(HUB.read_text()))
    assert any(".catalog" in b.get("modules", []) for b in blocks)
    screen = next(b for b in blocks if b.get("id") == "hub")
    url = Mock(return_value="/interview?i=test&new_session=1")
    html = Template(screen["subquestion"]).render(
        template_categories=catalog.template_categories, interview_url=url,
    )
    for title in catalog.CATEGORIES.values():
        assert title in html
    for entry in catalog.TEMPLATES:
        assert entry["title"] in html
        if installed:
            url.assert_any_call(i=entry["interview"], new_session=1)
    assert html.count("Start interview") == url.call_count
    assert url.call_count == (len(catalog.TEMPLATES) if installed else 0)
    assert ("not installed" in html) == (not installed)


def test_missing_file_and_multiple_interviews(monkeypatch, tmp_path):
    first = catalog.TEMPLATES[0]
    second = dict(first, interview="docassemble.cphother:missing.yml")
    monkeypatch.setattr(catalog, "TEMPLATES", [first, second])
    monkeypatch.setattr(catalog, "files", lambda package: tmp_path)
    groups = dict(catalog.template_categories())
    entries = groups[catalog.CATEGORIES[first["path"].split("/")[0]]]
    assert [e["installed"] for e in entries] == [False, False]


def test_starter_is_a_separate_draft_and_cannot_overwrite_files(tmp_path):
    create_package(tmp_path, "cphintake", "Intake: family law")
    project = tomllib.loads((tmp_path / "pyproject.toml").read_text())
    assert project["project"]["name"] == "docassemble.cphintake"
    path = tmp_path / "docassemble/cphintake/data/questions/start.yml"
    metadata, screen = yaml.safe_load_all(path.read_text())
    assert metadata["metadata"]["title"] == "Intake: family law"
    assert screen["id"] == "draft"
    with pytest.raises(ValueError):
        create_package(tmp_path, "cphother", "New")
    with pytest.raises(ValueError):
        create_package(tmp_path / "new", "../file", "New")
