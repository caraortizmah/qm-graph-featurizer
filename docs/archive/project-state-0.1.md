# Project state archive: release 0.1 (0.1.0)

Moved unchanged from `docs/project-state.md` on 2026-12-03, after 0.1.0 was published on PyPI, so that file shows only the current state. Nothing here is lost or rewritten: the current state, the decisions in force, the open questions and the Future list stay in [project-state.md](../project-state.md); the full history is also in git, the reasons in the [ADRs](../adr/), and the changes for users in the [CHANGELOG](../../CHANGELOG.md).

## Where we were: the 0.1.0 work

- The working scripts are frozen in `tests/reference/`: `ETDAC_featuring.py` (pi-pi: aromatic-aromatic and aromatic-sp2 interactions) and `ETDAC_sfeaturing.py` (pi-S: sulfur-aromatic and sulfur-sp2 interactions). Their 20-sample inputs and reference outputs are in `tests/data/pi_pi/` and `tests/data/pi_s/`, each with a README.
- Both scripts reproduce their committed reference outputs (`tests/data/*/reference/`) exactly, also when run inside the new data folders: 20/20 samples, every array, maximum difference 0 (checked 2026-12-02 on Python 3.13, numpy 2.5, pandas 3.0, h5py 3.16, ASE 3.30, RDKit 2026.09).
- The package `qm_graph_featurizer` installs with pip and gives the command `qm-graph-featurizer etdac`, which reproduces both references with provenance (`pytest`: 6 passed; on Python 3.11 and 3.13 in a dry run, 3.14 on the development computer). The ETDAC file is read once; an existing output is never overwritten.
- `get_sp2_noaromatic_index` uses `not` instead of `~` on a bool (D3); the selection is unchanged.
- CI runs `pytest` on Python 3.11 and 3.14 on every push and pull request, plus a build and metadata check on 3.11; green since 2026-12-02 (CI badge in the README).
- The README (install with pip, run, inputs, output, pending questions, licence; absolute links for PyPI) and the CHANGELOG (section [0.1.0] - 2026-12-03) are ready for the release.
- The test data follow the project's folder hierarchy: `tests/data/<set>/structures/` (no `pdb_arch/<set>/` level); the references were run again with the frozen scripts on this layout: every array and file attribute unchanged, only the `name` attribute of each sample holds the new path (D20).
- 0.1.0 is published on PyPI (2026-12-03): tag `v0.1.0`, release workflow (build and tests, TestPyPI, then PyPI by trusted publishing), GitHub release. `pip install qm-graph-featurizer` installs it; the example run gives the 20 samples with provenance `qm_graph_featurizer 0.1.0`.
- The approval of the PyPI upload did not apply: on the GitHub page of the `pypi` environment, adding the tag rule `v*` had cleared the selected required reviewer, so the upload ran without waiting. Both rules are now set (required reviewer and `v*` tags). Before each tag, check on the environment's page that both rules are listed.
- Not yet done: the archive of this plan (step 8).

## Target for 0.1.0

A minimal release that claims the name on PyPI and is built so the full plan can grow from it without reshaping it: `pip install qm-graph-featurizer` installs the command `qm-graph-featurizer`, whose `etdac` mode reproduces both reference outputs; golden tests prove it; a minimal CI runs them; README, LICENSE and CHANGELOG are in place. The results of the scripts are kept as they are, including the known issues of ADR 0001.

## Decisions no longer in force

None: decisions D1 to D20 all stay in force in [project-state.md](../project-state.md).

## Plan of 0.1.0 (steps 0 to 7)

- [x] 0. Documentation skeleton: this file, ADRs 0001-0003, `CHANGELOG.md`; private notes in `.notes/`
- [x] 1. Test data reorganised (D12)
- [x] 2. Build file and licence: `pyproject.toml`, `LICENSE`, `.gitignore`, `MANIFEST.in`, `src/qm_graph_featurizer/__init__.py`
- [x] 3. Golden tests written first (red)
- [x] 4. The package: the scripts' science as modules, the `etdac` mode, provenance (green)
- [x] 5. Minimal CI
- [x] 6. README, CHANGELOG with the pending questions of ADR 0001
- [x] 6b. Test data paths follow the project's folder hierarchy; references run again (D20)
- [x] 7. Release: workflow, TestPyPI, PyPI, GitHub release
