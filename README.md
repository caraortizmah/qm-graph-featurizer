# qm-graph-featurizer

[![CI](https://github.com/caraortizmah/qm-graph-featurizer/actions/workflows/ci.yml/badge.svg)](https://github.com/caraortizmah/qm-graph-featurizer/actions/workflows/ci.yml)

Turns pairs of interacting amino acids and their electron transition density atomic contribution (ETDAC) matrices into graphs for machine learning: node features, an edge list and edge features per sample, in one HDF5 file. The ETDAC matrices come from X-ray absorption calculations of charge transfer in pi-stacked amino acids ([https://doi.org/10.1039/D4CP04615C](https://doi.org/10.1039/D4CP04615C)).

**Status:** in development. The first release, 0.1.0, is in preparation and not yet on PyPI; install from source.

```mermaid
flowchart LR
    A["qm-etdac-calculator<br/>ETDAC matrices (.h5)"] --> C["qm-graph-featurizer etdac"]
    B["Structures (.pdb)<br/>structure list, conditions"] --> C
    C --> D["Features (.h5)<br/>nodes, edges, edge features"]
    D --> E["qm-graph-embedder"]
```

## Install (from source)

    git clone https://github.com/caraortizmah/qm-graph-featurizer.git
    cd qm-graph-featurizer
    python3 -m venv .venv && . .venv/bin/activate
    python -m pip install -e .

Python 3.11 or newer; the dependencies (numpy, pandas, h5py, ASE, RDKit) install with pip.

## Run

On the pi-pi example data set in this repository (the structure list holds paths relative to its folder, so the command runs there):

    cd tests/data/pi_pi
    qm-graph-featurizer etdac --interaction pi \
        --conditions conditions_etdac_1.txt \
        --structures list_20pdb_files_1.txt \
        --etdac data_etdac_matrix_pi.h5 \
        --output /tmp/features_pi.h5

`--interaction pi`: aromatic-aromatic and aromatic-sp2 interactions; `--interaction spi`: sulfur-aromatic and sulfur-sp2 interactions (example data in `tests/data/pi_s`). An existing output file is never overwritten. `qm-graph-featurizer --help` lists the options.

## Inputs

| Option | File | Format |
|--------|------|--------|
| `--conditions` | conditions of the run | one `key: value` per line; `cols` (the columns of a structure table) and `core_atm` (element of the core atoms, e.g. `'C'` or `'S'`) are used; the others (e.g. `edge`: the X-ray absorption edge, K or L) are stored as metadata |
| `--structures` | structure list | one `hash,structure file` per line, e.g. `f000,pdb_arch/pi_pi/1444Z_F103.I_Y161.I.capH.pdb`; each structure holds two residues |
| `--etdac` | ETDAC matrices | `.h5` file written by qm-etdac-calculator, one group `sample_<hash>` per sample |

The values in the conditions file are read with Python's `eval()` (for example `np.array([0, 1, 2])`): use only conditions files you trust.

## Output

One group `sample_<hash>` per sample, with:

| Dataset | Content |
|---------|---------|
| `Node_features` | per atom: element (C, N, O, H, S), core, virtual, residue (aa_1, aa_2) |
| `Edge_list` | edges from every core atom to every atom (2 x number of edges) |
| `Edge_features` | per edge: ETDAC value, normalised distance, two interaction categories, two cross-feature flags |

The conditions of the run and its provenance (program, version, UTC time, input files with SHA-256) are stored as file attributes.

Two behaviours of the original scripts are kept as they are and are pending questions, to be checked later: see [ADR 0001](https://github.com/caraortizmah/qm-graph-featurizer/blob/main/docs/adr/0001-scripts-are-the-reference.md).

## For developers

`python -m pip install -e ".[dev]"`, then `pytest` (golden tests against the committed reference outputs). Where the project stands, its decisions and plan: [docs/project-state.md](https://github.com/caraortizmah/qm-graph-featurizer/blob/main/docs/project-state.md); decision records: [docs/adr/](https://github.com/caraortizmah/qm-graph-featurizer/tree/main/docs/adr); changes: [CHANGELOG.md](https://github.com/caraortizmah/qm-graph-featurizer/blob/main/CHANGELOG.md).

## Licence

AGPL-3.0-or-later ([LICENSE](https://github.com/caraortizmah/qm-graph-featurizer/blob/main/LICENSE)).
