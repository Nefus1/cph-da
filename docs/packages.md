# Maintain template packages

The root project builds `docassemble.cphda`. Its [catalog](../docassemble/cphda/catalog.py)
lists packages by category. Each `templates/<category>/<slug>/` folder
is a Git subtree containing a snapshot of one standalone branch. The
branch holds the editable source. The folder lets reviewers browse and
test the exact copy accepted by the hub.

Use Python 3.11 or later for development and Git with `git subtree`.
Run these commands from the hub checkout. Use separate virtual environments
for the hub and any package with conflicting dependencies.

## Update one package

1. Create a working directory for the package branch.

   ```sh
   git fetch origin
   git worktree add ../msa-ca package/msa-ca
   ```

2. Work in `../msa-ca`. Follow the [MSA guide](../templates/msa/california/)
   to rebuild documents, run tests and bump the version. Commit the changes
   on that branch and push to `origin`. For review, open a pull request
   targeting the package branch.
3. In a clean hub checkout, pull the updated snapshot. The helper reads
   the branch from the catalog and runs `git subtree pull --squash`.

   ```sh
   git switch -c update-msa origin/main
   python tools/pull_template.py msa/california
   git diff --stat origin/main...HEAD
   python -m pip install -r requirements-dev.txt
   python -m pytest -q
   ```

4. Push the hub update for review. **Use a merge commit** when merging a
   subtree addition or update. Squashing the pull request discards the
   subtree history that Git uses to find the previous import.
5. To deploy, upload the package branch ZIP in Docassemble. For the
   exact snapshot accepted by the hub, build the ZIP locally instead.

   ```sh
   git archive --format=zip --output=../msa-ca.zip HEAD:templates/msa/california
   ```

A template can be updated on the server independently of a hub release.
Update the hub package too when its catalog or launcher changes.

## Create a package

For example, to prepare an intake interview, start an empty branch
with its own history. The starter writes a draft screen with an Exit button.

```sh
git worktree add --orphan -b package/intake-family ../intake-family
python tools/new_package.py ../intake-family cphfamilyintake "Family law intake"
```

Use Git 2.42 or later for `worktree add --orphan`. Choose a unique
`cph...` suffix. Keep it stable so Docassemble can identify updates.
Implement the interview in the new working directory, replace the
draft screen, add scenario tests and verify the package on a test server.
Use fictional data. Keep all supporting files inside the new package.

Once it is ready, publish that branch and import it into the hub.

```sh
git -C ../intake-family add .
git -C ../intake-family commit -m "Add family law intake interview"
git -C ../intake-family push -u origin package/intake-family
git subtree add --prefix=templates/intake-forms/family --squash origin package/intake-family
```

Append a record to `TEMPLATES` in [catalog.py](../docassemble/cphda/catalog.py).

```python
{
    "path": "intake-forms/family",
    "branch": "package/intake-family",
    "interview": "docassemble.cphfamilyintake:start.yml",
    "title": "Family law intake",
    "summary": "Collect contact information and case details for attorney review.",
},
```

Update the category README and the root table with the branch and
download link. The ZIP URL uses the pattern
`https://github.com/Nefus1/cph-da/archive/refs/heads/package/intake-family.zip`.
Run hub checks, bump the hub version, commit, and merge with a merge commit.

## Add a category

Add the folder slug and display title to `CATEGORIES` in the catalog.
Create `templates/<slug>/README.md` and link it from the root table.
The hub will show an empty category until you register its first package.
Use a separate folder and branch for each additional template in that category.

## Verify the hub

```sh
python -m pip install -r requirements-dev.txt
python -m pytest -q
dayamlchecker --no-url-check docassemble/cphda/data/questions/*.yml
python -m build --wheel
```

CI also installs the hub alone and with all snapshots, checking the
interview entry points in the installed packages. Run each package's own
tests from that package's directory. Before production use, open the
hub on a test server, launch each updated interview and check its outputs.
