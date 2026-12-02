# ADR 0001: The ETDAC scripts are the numerical reference of 0.1.0

- Status: accepted
- Date: 2026-12-02

## Context

The science of this repository exists as two scripts, `ETDAC_featuring.py` (pi-pi) and `ETDAC_sfeaturing.py` (pi-S), run on the full data sets of the research (4891 structures for pi-pi). Small versions with 20 samples each are committed in `test/` with their inputs and outputs. The first release must reproduce what the scripts computed, before any scientific change. Reading the scripts found two pending questions, whose answers may change results, and one construct that works only by accident.

## Decision

1. The scripts, as run on the committed 20-sample data, are the numerical reference: `test/ref_output/data_etdac_features_pi.h5` and `data_etdac_features_spi.h5` become the golden references of the package's tests. Frozen copies of the scripts are kept in the tests.
2. The behaviour behind the two pending questions is kept in 0.1.0, recorded below; it is checked and tested against its intended purpose later, and any change comes with an updated golden reference.
3. One change is made in 0.1.0: `~b.GetIsAromatic()` in `get_sp2_noaromatic_index` becomes `not b.GetIsAromatic()`.

### Pending question 1: cross-feature flags at subset positions

`cross_edge_feat_inter_ct` (and `cross_edge_feat_pi_stack` in the structure-only scripts) selects the edges of a category, compares their values with the threshold, and writes the flags at the positions within that selection, not at the positions of the selected edges.

Minimal example: category on edges 2 and 5 of 6, values above the threshold on both:

    cat    = [0, 0, 1, 0, 0, 1]
    flags  = [1, 1, 0, 0, 0, 0]   (written)
    edges  = [0, 0, 1, 0, 0, 1]   (positions of the selected edges)

On the reference data: pi-pi, none of the 379 flags falls on a selected edge (differences in 16 of 20 molecules); pi-S, 244 positions differ between the 190 flags and the selected edges (differences in 17 of 20 molecules).

### Pending question 2: ETDAC matrix matched to edges by position only

The ETDAC matrix is flattened row by row and stacked next to the edge list without checking that its rows are the core atoms and its columns all atoms, in order. All 40 reference samples match; an input whose core selection differs from the element rule but has the same count would be mismatched silently.

### The `~bool` change

On a Python bool, `~` is the bitwise inversion of the integer (`~True == -2`, `~False == -1`); combined with `&` on `True` it happens to select the right atoms. Python 3.13 warns that it will be removed in 3.16. `not` gives the same selection; the golden tests prove the outputs are unchanged.

## Alternatives considered

- Change the behaviour in 0.1.0: rejected; the first release reproduces the reference, and any change needs the intended purpose, explained later.
- Keep `~` as well: rejected; the package would stop working on Python 3.16 for no scientific reason.

## Consequences

- The golden tests compare values with a tolerance, never files byte for byte (provenance attributes and HDF5 layout differ).
- The README and the CHANGELOG of 0.1.0 state the two pending questions.
- Changing the behaviour behind a pending question changes results: a new reference, a CHANGELOG entry and a new minor version (0.x).
