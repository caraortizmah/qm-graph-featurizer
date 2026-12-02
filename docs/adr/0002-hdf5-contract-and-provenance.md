# ADR 0002: HDF5 files as the contract of the workflow, with provenance

- Status: accepted
- Date: 2026-12-02

## Context

qm-graph-featurizer sits between two packages: qm-etdac-calculator writes the ETDAC matrices it reads (`sample_<hash>/ETDAC_matrix`, with file-level provenance, its ADR 0006), and qm-graph-embedder reads the graphs it writes. The scripts write one group per sample, `sample_<hash>`, with the datasets `Node_features`, `Edge_list`, `Edge_features`, the attributes `name` and `hash`, and the conditions as file-level attributes. They record no program, version, time or inputs.

## Decision

1. The HDF5 layout of the scripts is kept: same groups, datasets, attributes and conditions attributes, so existing readers keep working.
2. Every output file also gets the four provenance attributes of qm-etdac-calculator: `program` (`qm_graph_featurizer`), `program_version`, `created_utc` (ISO 8601, UTC, to the second) and `input_files` (JSON list of `{"path", "sha256"}` for the conditions file, the structure list, every structure file and the ETDAC file), written with `json.dumps(..., ensure_ascii=True)`.
3. The packages share files, not code: qm-graph-featurizer does not import qm_etdac_calculator.

## Alternatives considered

- No provenance in 0.1.0: rejected; the attributes are a few lines, and the output is the contract with the next package.
- A sidecar metadata file: rejected, as in qm-etdac-calculator; it can get lost or mismatched.
- Importing qm_etdac_calculator to read its files: rejected; a file format is a looser and testable coupling.

## Consequences

- Results are compared by value, never by checksum (`created_utc` differs between runs).
- The meaning and count of the feature columns are not yet recorded in the file (Future, first for 0.2.0).
