# CPH Docassemble template hub

Browse templates by document type. Each package has its own Git branch,
version, tests and Docassemble interview. The hub lists every category and
offers a **Start interview** button for each installed template.

| Category | Available packages | Source |
| --- | --- | --- |
| [Marital settlement agreements](templates/msa/) | [California MSA and drafting memo](templates/msa/california/) | [package/msa-ca](https://github.com/Nefus1/cph-da/tree/package/msa-ca) |
| [Eviction notices](templates/eviction-notices/) | None published | |
| [Stipulated judgments](templates/stipulated-judgments/) | None published | |
| [Intake forms](templates/intake-forms/) | None published | |
| [Estate planning](templates/estate-planning/) | None published | |
| [Powers of attorney](templates/powers-of-attorney/) | None published | |

## Install on Docassemble

1. In **Package Management**, install the hub from
   `https://github.com/Nefus1/cph-da#egg=docassemble.cphda`.
   Select `main` after the hub is merged. To test the pull request, select
   `codex/template-hub`.
2. Download the [California MSA branch ZIP](https://github.com/Nefus1/cph-da/archive/refs/heads/package/msa-ca.zip).
   Upload the ZIP in **Package Management**. Repeat with the branch ZIP
   for each additional package you want.
3. Open `/start/cphda/hub` on the server. Start the MSA from its card or
   open `/start/cphmsaca/ca_msa` directly.

Docassemble can reuse the same installation record for [matching Git
URLs](https://github.com/jhpyle/docassemble/blob/master/docassemble_webapp/docassemble/webapp/utils/helpers.py).
Use Git for the hub and ZIP uploads for the template branches. Each ZIP
has a distinct package name. To update one installed template, upload
its new ZIP. The hub checks package availability when the page renders.

## Maintain templates

Edit the standalone package branch. Pull a reviewed version into the hub
when ready. For example, from a clean hub checkout with Git subtree installed,
run the following to update only the California MSA folder.

```sh
python tools/pull_template.py msa/california
```

This updates the source snapshot in Git. It does not deploy code to a server.
See the [package guide](docs/packages.md) for the starter, update workflow
and instructions for adding categories.

The original [FastAPI and React app](docs/legacy-app.md) remains in place.
Its seed files under `backend/templates/` use a separate format and are
excluded from the Docassemble package.

These interviews generate drafts for attorney review. They do not provide legal advice.
