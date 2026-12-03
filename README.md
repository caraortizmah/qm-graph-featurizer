# qm-graph-featurizer

[![CI](https://github.com/caraortizmah/qm-graph-featurizer/actions/workflows/ci.yml/badge.svg)](https://github.com/caraortizmah/qm-graph-featurizer/actions/workflows/ci.yml)
[![PyPI](https://img.shields.io/pypi/v/qm-graph-featurizer)](https://pypi.org/project/qm-graph-featurizer/)
[![Python](https://img.shields.io/pypi/pyversions/qm-graph-featurizer)](https://pypi.org/project/qm-graph-featurizer/)

Turns pairs of interacting amino acids (at least one of them aromatic, the other aromatic or with sp2 atoms, or any other pair of interest; release 0.1.0 also covers sulfur-aromatic pairs as a special case) and their electron transition decomposition atomic contribution (ETDAC) matrices into graphs for machine learning: node features, an edge list (donor->acceptor) and edge features (excited-state charge-transfer contribution) per sample, in one HDF5 file. The ETDAC matrices come from the theoretical analysis of charge transfer in $\pi$-stacked amino acids via excited-state calculations of X-ray absorption ([https://doi.org/10.1039/D4CP04615C](https://doi.org/10.1039/D4CP04615C)).

**Status:** first release, 0.1.0, on PyPI. The interface may still change in 0.x versions (see the [CHANGELOG](https://github.com/caraortizmah/qm-graph-featurizer/blob/main/CHANGELOG.md)).

```mermaid
flowchart LR
    S["Structures (.pdb)<br/>two residues per sample"] --> G["qm-graph-featurizer"]
    D["Descriptor matrices (.h5)<br/>e.g. ETDAC from qm-etdac-calculator<br/>rows: core atoms (donors)<br/>columns: all atoms (acceptors)"] --> G
    G --> Q["QM descriptor: ETDAC"]
    G --> C["Chemical information<br/>aromatic, sp2, sulfur, ..."]
    G -.-> X["Other QM spectroscopic descriptor<br/>core to virtual (future)"]
    Q --> QE["Directed edges: core atoms to all atoms<br/>donor to acceptor, self-edges included<br/>(not a symmetric pairwise matrix)"]
    QE --> QF["ETDAC value per edge:<br/>excited-state charge-transfer contribution"]
    C --> CN["Nodes: every atom<br/>element, core, residue"]
    C --> CF["Distance and interaction categories<br/>(pi-pi, pi-sp2, S-pi, S-sp2)"]
    QF --> FL["Flags: ETDAC above a threshold<br/>within a category"]
    CF --> FL
    X -.-> XF["Features of the new descriptor"]
    QF --> O["One graph per sample (.h5):<br/>ETDAC features + chemical features"]
    CN --> O
    CF --> O
    FL --> O
    XF -.-> O
```

Dotted arrows: planned, not yet available.

The main edge feature is the excited-state charge-transfer contribution of each atom pair, taken from the ETDAC matrices. The case of most interest is charge transfer from donor to acceptor mediated by $\pi$-$\pi$ or other $\pi$-related interactions. The edges follow from the input: with ETDAC matrices, every core atom (donor) connects to every atom (acceptor), itself included; another descriptor as input would give other edges and edge features. The initial goal is to find excited-state charge-transfer patterns (aromatic-aromatic, sulfur-aromatic and other $\pi$-related contacts) when the graphs are clustered downstream by qm-graph-embedder. Beyond this goal, an atom-resolved quantification of charge transfer could serve other areas, for example machine-learning models of excited-state dynamics, or machine-learned interatomic potentials that account for charge transfer.

## Install

    python -m pip install qm-graph-featurizer

From source:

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
| `--structures` | structure list | one `hash,structure file` per line, e.g. `f000,structures/1444Z_F103.I_Y161.I.capH.pdb`; each structure holds two residues |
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
