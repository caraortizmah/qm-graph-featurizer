# ADR 0003: One command with a mode per kind of featurization

- Status: accepted
- Date: 2026-12-02

## Context

The scripts take their inputs from hard-coded file names. Two families exist: the ETDAC featurizers (structures plus the ETDAC matrices, quantum-mechanical input) and the structure-only featurizers (structures only). Future inputs, such as FMO/PIEDA energies, would replace the ETDAC file with another source. Adding them later must not break the command users already run.

## Decision

The command `qm-graph-featurizer` has one mode per kind of featurization. Each mode declares its own inputs; all modes write the HDF5 layout of ADR 0002. Within a mode, `--interaction` chooses the pair types. The first mode is:

    qm-graph-featurizer etdac --interaction {pi,spi} --conditions F --structures F --etdac F --output F

`pi` is the aromatic-aromatic and aromatic-sp2 featurization (`ETDAC_featuring.py`), `spi` the sulfur-aromatic and sulfur-sp2 one (`ETDAC_sfeaturing.py`).

## Alternatives considered

- One flat command with optional inputs: rejected; which inputs are required would depend on other options, and errors get harder to explain.
- One command per featurizer: rejected; several entry points to document and install for one data contract.

## Consequences

- A later `structure` mode (structure-only featurizers) or an FMO/PIEDA mode is an addition, not a breaking change.
- Structure paths in the list are resolved as in the scripts (the current folder) in 0.1.0; resolving them against the list's folder is in the Future list.
