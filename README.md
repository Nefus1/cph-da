# California Marital Settlement Agreement

This standalone Docassemble package produces an agreement and an attorney
drafting memo in Word and PDF. It runs with or without the [CPH hub](https://github.com/Nefus1/cph-da).
The interview and builder come from [cph-da PR #6](https://github.com/Nefus1/cph-da/pull/6)
at `ffbb666`.

Download the [package ZIP](https://github.com/Nefus1/cph-da/archive/refs/heads/package/msa-ca.zip)
from `package/msa-ca`. Upload it in Docassemble **Package Management**
and open `/start/cphmsaca/ca_msa`. The full interview ID is
`docassemble.cphmsaca:ca_msa.yml`. Use the ZIP for updates too. Docassemble
can treat two Git installs from the same repository URL as the same package.

Edit this branch to release an update. Bump the version in `pyproject.toml`
and `docassemble/cphmsaca/__init__.py` together, run the checks below, and
push. The hub can then pull this branch into `templates/msa/california/`.

## Interview

An MSA questionnaire for a dissolution of marriage. It is organized into
navigable sections, and each one has a review screen:

1. **Case and parties.** County and case number, party names and how the
   agreement refers to them, dates of marriage and separation (Fam. Code
   § 70), counsel, and translation. The captioned format takes its
   attorney header from the Petitioner's counsel (or the Respondent's, or
   the self-represented Petitioner) and asks only for the address, phone,
   and email.
2. **Children.** Children's names and birthdates, legal and physical custody,
   regular schedule (alternating weeks, 2-2-5-5, 2-2-3, alternate weekends,
   supervised, custom, or an attached FL-341), holidays, travel, communication,
   right of first refusal, and UCCJEA/§ 3048 recitals.
3. **Child support.** Incomes, timeshare, guideline amount, and the agreed
   amount. If the agreed amount differs from guideline, the interview requires
   the Fam. Code § 4065(a) declarations, and blocks a deviation when support
   is assigned to the county. It also covers § 4062 add-ons (equal,
   income-proportional, or custom split), health insurance, the dependency
   exemption and Form 8332, life insurance, and the earnings assignment or a
   § 5260 stay.
4. **Spousal / partner support.** Pay, mutual waiver, or reservation. Covers
   fixed-term, month-count, Richmond, or open-ended duration;
   modifiability (§ 3591(c)); remarriage (§ 4337); long-duration jurisdiction
   (§ 4336), which the interview detects automatically; cohabitation (§ 4323);
   the Gavron notice; and arrears.
5. **Property and debts.** Laid out like the LASC judgment form
   (items 501–504): one screen lists the property awarded and confirmed to
   each party, whether community or separate, and one lists the debts, one
   item per line. Either screen can instead record "There are no assets (or
   debts) to be disposed of by the court." The article ends with the
   omitted-assets (§ 2556), transfer-documents, and characterization (§ 852)
   paragraphs. The interview does not compute an equal division; put any
   equalizing payment under additional terms.
6. **Other terms.** Taxes, attorney's fees, restoration of former names,
   insurance, estate planning (Prob. Code §§ 5600, 6122), dispute resolution,
   and free-form additional provisions. The agreement always merges into the
   judgment, binds the parties when signed, and asks the court to keep
   jurisdiction under CCP § 664.6.
7. **Disclosures and signing.** First asks whether a Stipulation and Waiver
   of Final Declaration of Disclosure (FL-144) is or will be filed. If yes,
   the agreement recites the § 2105(d) waiver and the disclosure questions
   are skipped. If no, it asks about each party's preliminary declaration
   and the final declarations. Then notary acknowledgment pages (with the
   statutory notice in a bordered box) and signature dates.
8. **Review and documents.** A final review lists every item that blocks
   judgment. The agreement renumbers its articles automatically as clauses
   drop in or out. The **drafting memo** lists blocking issues,
   attorney-review flags, and a filing checklist (FL-191, FL-192,
   FL-195/FL-435, FL-144, QDROs, deeds, DMV, the § 2339 status date).

Output follows house style: Times New Roman 12 pt with no line numbers, for use
on the firm's own pleading paper. The captioned "attachment" format adds the
attorney header and court caption.

## Repository layout

```
docassemble/cphmsaca/
  msa_util.py                  # list parsing, labels, marriage length, section counter
  data/questions/
    cph_shared.yml             # package CSS and footer
    ca_msa.yml                 # MSA entry point: metadata, sections, interview order, case & parties
    ca_msa_children_support.yml
    ca_msa_property.yml
    ca_msa_terms.yml
    ca_msa_documents.yml       # final review, drafting memo, attachments
    ca_msa_glossary.yml        # {term} popover definitions
  data/templates/ca_msa.docx   # generated - do not edit by hand (see below)
  data/static/cph.css
tools/build_ca_msa_template.py # source of the MSA clause text; builds ca_msa.docx
tests/                         # offline tests with docassemble stubs
```

## Editing the MSA clause text

Do not edit `ca_msa.docx` in Word. The clause text lives in
`tools/build_ca_msa_template.py`, which places every Jinja2 tag in a single
Word run, so Word cannot split tags or insert smart quotes into them. To change
the text:

```bash
pip install -r requirements-dev.txt
python tools/build_ca_msa_template.py      # rewrites data/templates/ca_msa.docx
python -m pytest -q tests                   # renders four sample cases
```

Conventions used in the builder:

- `article('TITLE')` starts a numbered article. `para('Heading', 'text')` adds
  a numbered paragraph. Numbers come from `sec.article()` and `sec.para()`, so
  conditional clauses never leave gaps.
- Put conditional blocks between `ctl('{%p if ... %}')` and
  `ctl('{%p endif %}')`.
- Wrap any free text a user types that ends a sentence in `period(...)`, so
  "6:00 p.m." does not become "6:00 p.m..".

## Tests and checks

```bash
python -m pytest -q tests
for f in docassemble/cphmsaca/data/questions/*.yml; do dayamlchecker --suppress EA510 --no-url-check "$f"; done
```

The tests stub Docassemble's objects and, for each sample case, they:

- run the interview's code blocks and validation code;
- render every Mako string on every screen (each screen must render in at
  least one case);
- evaluate the table columns;
- render the DOCX, checking that no tags are left and that the article and
  paragraph numbering is consecutive.

CI runs the same checks on every push. dayamlchecker's `EA510` (yes/no
shorthand) is a style preference and is ignored.

The tests do not replace a live run on the server. After any change, run the
interview in the Playground at least once and download both documents.

---

These interviews assemble drafts for review by a California-licensed attorney.
They are not legal advice.
