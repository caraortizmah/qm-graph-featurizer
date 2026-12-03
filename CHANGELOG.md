# Changelog

All notable changes to this project are documented in this file. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and the project uses [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.1.0] - 2026-12-03

First release: the featurization scripts `ETDAC_featuring.py` and `ETDAC_sfeaturing.py` as an installable package, reproducing their results.

### Added

- The command `qm-graph-featurizer etdac --interaction {pi,spi}`: node features, edge list and edge features of every sample, from the structures and the ETDAC matrices of qm-etdac-calculator, in one HDF5 file with the layout of the scripts. `pi`: aromatic-aromatic and aromatic-sp2 interactions; `spi`: sulfur-aromatic and sulfur-sp2 interactions.
- Provenance in every output file: program, version, UTC time and the input files with their SHA-256.
- An existing output file is never overwritten; an incomplete one is removed when a run fails.
- Golden tests against the scripts' outputs on 20 pi-pi and 20 pi-S samples; CI on Python 3.11 and 3.14.

### Changed (compared with the scripts)

- File names are command options instead of names written in the code.
- The ETDAC file is read once.
- The sp2 selection uses `not` instead of `~` on a bool (removed in Python 3.16); the selected atoms are the same.

### Pending questions

Two behaviours of the scripts are kept unchanged and will be checked against their intended purpose later: the cross-feature flags are written at positions within the selected edges, and the ETDAC matrix is matched to the edges by position only ([ADR 0001](https://github.com/caraortizmah/qm-graph-featurizer/blob/main/docs/adr/0001-scripts-are-the-reference.md)).
