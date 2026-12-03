# Project state: qm-graph-featurizer

_Last updated: 2026-12-03 - Release 0.1.0 published on PyPI; plan of 0.1.0 archived_

## How to resume

This file is the public context for a new conversation on this repository. The private notes (`.notes/`, not in git) hold the working prompt and the collaboration rules; start a new conversation with "Read `.notes/restart.md` and follow it." The archive (`docs/archive/`) holds finished plans; read it only when a question needs the history.

## Where we are

- Release 0.1.0 is published on PyPI (`pip install qm-graph-featurizer`) and on GitHub (tag `v0.1.0`, 2026-12-03). `pytest` gives 6 passed, including the golden tests on 20 pi-pi and 20 pi-S samples; CI is green on Python 3.11 and 3.14. The finished plan of 0.1.0 (steps 0 to 7) is in [archive/project-state-0.1.md](archive/project-state-0.1.md).
- The command `qm-graph-featurizer etdac --interaction {pi,spi}` reproduces the scripts' results (frozen in `tests/reference/`, golden references in `tests/data/<set>/reference/`) and records provenance in every output; the two pending questions of ADR 0001 are kept as they are.
- The PyPI upload of 0.1.0 ran without the planned approval (the GitHub page had cleared the required reviewer when the tag rule was added); the `pypi` environment now has both rules. Before each tag, check on the environment's page that both rules are listed.
- Next: a task from the Future list, chosen and sized (the hashed lock file is first for 0.2.0).

## Decisions

Decisions keep their IDs; they are grouped by topic, the science first.

### Science and reference

| ID | Decision | Record |
|----|----------|--------|
| D1 | The two ETDAC scripts, as run on the committed 20-sample data, are the numerical reference of 0.1.0; their outputs, now in `tests/data/pi_pi/reference/` and `tests/data/pi_s/reference/`, are the golden references. | ADR 0001 |
| D2 | Problems found in the scripts that change results are recorded with a minimal example and kept in 0.1.0 (cross-feature flags at subset positions; ETDAC matrix matched to edges by position only). Their changes are decided later, with an updated golden reference. | ADR 0001 |
| D3 | One exception: `~b.GetIsAromatic()` becomes `not b.GetIsAromatic()`; it selects the same atoms (golden tests prove it) and avoids an error from Python 3.16. | ADR 0001 |
| D4 | `edge: 'K'` or `'L'` in the conditions files is the X-ray absorption edge; it is metadata, stored in the output and not used in the calculation. | here |
| D18 | The hydroxyl O of Tyr is sp2 (as RDKit types it), so it belongs to the aromatic-sp2 category: intended, confirmed 2026-12-02. | here |

### Interface and data contract

| ID | Decision | Record |
|----|----------|--------|
| D5 | The command has modes, one per kind of featurization; each mode declares its own inputs and all write the same HDF5 layout. First mode: `qm-graph-featurizer etdac --interaction {pi,spi} --conditions F --structures F --etdac F --output F`. | ADR 0003 |
| D6 | The HDF5 files are the contract between the packages of the workflow: qm-etdac-calculator writes the ETDAC input, qm-graph-embedder reads the output. qm-graph-featurizer does not import qm_etdac_calculator. | ADR 0002 |
| D7 | Every output file gets the provenance attributes of qm-etdac-calculator (its ADR 0006): `program`, `program_version`, `created_utc`, `input_files` (JSON list of path and SHA-256). | ADR 0002 |

### Packaging and engineering

| ID | Decision | Record |
|----|----------|--------|
| D8 | Version 0.1.0 (semantic versioning, 0.x: the interface may still change). | here |
| D9 | Distribution name `qm-graph-featurizer`, import name `qm_graph_featurizer`; `src/` layout; one `pyproject.toml` (setuptools); the version only in `__init__.py`. Same conventions as qm-etdac-calculator. | here |
| D10 | Licence AGPL-3.0-or-later: like GPL-3.0, plus source for users of a modified version offered over a network; compatible with qm-etdac-calculator (GPL-3.0-or-later). | here |
| D11 | Python >= 3.11. | here |
| D12 | Test data moves to `tests/data/pi_pi/` and `tests/data/pi_s/` (inputs, a README, `reference/` with the script's output); frozen copies of the two scripts go to `tests/reference/`. `test/pop_matrices/` (inputs of qm-etdac-calculator) is not part of this repository; `old_data_etdac_matrix_pi.h5` (same values, no provenance) is removed. | here |
| D13 | A minimal CI (pytest on the oldest and newest supported Python, no lock, no linters) comes with the package and the golden tests, placed so it can grow. | here |
| D14 | Release through trusted publishing, reusing the release workflow of qm-etdac-calculator (TestPyPI, then PyPI after approval), with a plain install step until the hashed lock exists. | here |
| D15 | Private notes in `.notes/`, excluded via `.git/info/exclude`; public notes: this file and `docs/adr/`. | here |
| D16 | Development environment: a Python venv (`.venv`) with every dependency from PyPI, as users and CI install them; RDKit installs from pip. A conda environment is an option for developers, used only to provide Python, with the packages from pip. | here |
| D17 | The command never overwrites an existing output (one line, exit code 1) and removes an incomplete output when a run fails. | here |
| D19 | Temporary install policy in CI: plain `pip install -e ".[dev]"` until the hashed lock file exists (first for 0.2.0). | here |
| D20 | The structures of each data set are in `tests/data/<set>/structures/`; the lists use `structures/<file>`; the references were regenerated by the frozen scripts on this layout (values unchanged, `name` updated). | here |

## Plan

Steps 0 to 7 (release 0.1.0) are done; their plan is in [archive/project-state-0.1.md](archive/project-state-0.1.md). The next plan starts when a task from the Future list is chosen and sized (patch, minor or major).

## Open questions

- Cosmetic (next release): use the scientific symbols uniformly in the documentation (e.g. $\pi$ written as LaTeX math, rendered by GitHub; plain `pi` in code, Mermaid charts and messages), without breaking the ASCII rule (LaTeX math is ASCII). On PyPI the LaTeX shows as written ($\pi$).
- The two structure-only featurizers (`pi_stacking_featuring.py`, `pis_stacking_featuring.py`, untracked and excluded via `.git/info/exclude`): where they live until they become a `structure` mode, and their reference data (`conditions.txt` and the structure list they read are not in the repository).
- The core science behind the two kept pending questions of ADR 0001 (to be explained later) and the intended behaviour of the cross-feature flags.
- The lowest supported versions of numpy, pandas, h5py, ASE and RDKit (RDKit installs from pip on Python 3.11 to 3.14).
- Whether `group_name` in the conditions files (e.g. 'batchall_4891mol' for a 20-sample run) is kept as written or should describe the run.

## Future

### First for the next release (0.2.0)

- Hashed lock file (pip-tools, as qm-etdac-calculator ADR 0001): the first security update.
- Check and test the cross-feature flags (ADR 0001) against their intended purpose, to be explained; any change comes with an updated golden reference. Include a hand-computed boundary case (a value exactly at the threshold): the golden tests cannot tell `>` from `>=`.
- Check that the ETDAC matrix rows are the core atoms and its columns all atoms, in order, before stacking (ADR 0001).
- Record the meaning and count of the node and edge feature columns in the output file (attributes): the contract with qm-graph-embedder.

### Science

- A `structure` mode from the structure-only featurizers (no QM input).
- A mode with FMO/PIEDA energies as edge features.
- Carry the provenance of the ETDAC input file into the output.
- Document the validated scope: two fragments, two different residues, core atoms chosen by element, self-edges of the core atoms included; the `virtual` node column is constant (all atoms).

### Hardening

- `load_conditions` uses `eval()` on the parameter file: replace with a strict parser.
- Input validation, the project-folder policy and never-overwrite outputs, as in qm-etdac-calculator (its ADRs 0003, 0005, 0007).

### Engineering

- Ruff with security rules, mypy, pre-commit hooks, CI gating on them.
- Read the ETDAC file once (the scripts read it whole, then again per molecule).
- Code clean-up: duplicate `get_pairindices_edgelist`, misnamed `loadseveral_nodesnedges_h5py`, leftover prints, stale docstrings (8 vs 6 edge columns; "> 10%" vs thresholds 0.05 and 0.07; "excluding diagonal" for an edge list that includes the core atoms' self-edges).
- Structure paths resolved against the structure list's folder instead of the current folder.
- Logging with `--verbose` and `--debug`, a built-in self-check, a `check` mode, a JSON settings file, as in qm-etdac-calculator.
- A developer guide (`docs/development.md`): setting up the `.venv`, and the conda option (conda for Python only, packages from pip; no mixing of conda and pip packages).

### Scale

- The scripts load all ETDAC matrices into memory (4891 molecules in the full run): read per molecule.
