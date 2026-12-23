"""Directory of independently installed CPH interviews."""

from importlib.resources import files

__all__ = ["template_categories"]

# Keys match the directories under templates/. Each category can have many packages.
CATEGORIES = {
    "msa": "Marital settlement agreements",
    "eviction-notices": "Eviction notices",
    "stipulated-judgments": "Stipulated judgments",
    "intake-forms": "Intake forms",
    "estate-planning": "Estate planning",
    "powers-of-attorney": "Powers of attorney",
}

TEMPLATES = [
    {
        "path": "msa/california",
        "branch": "package/msa-ca",
        "interview": "docassemble.cphmsaca:ca_msa.yml",
        "title": "California marital settlement agreement",
        "summary": "Draft an agreement and an attorney memo in Word and PDF. "
                   "Covers custody, support, property, debts and disclosures.",
        "time": "20 to 45 minutes",
    },
]


def _installed(interview):
    package, question = interview.split(":")
    try:
        root = files(package)
    except ModuleNotFoundError as exc:
        if exc.name != package:
            raise
        return False
    return (root / "data" / "questions" / question).is_file()


def template_categories():
    """Recheck availability when the hub renders, including after package updates."""
    groups = {key: [] for key in CATEGORIES}
    for entry in TEMPLATES:
        category = entry["path"].split("/")[0]
        groups[category].append(dict(entry, installed=_installed(entry["interview"])))
    return [(title, groups[key]) for key, title in CATEGORIES.items()]
