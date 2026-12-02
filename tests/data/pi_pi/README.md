# Golden data set: pi-pi (Phe-Tyr), 20 samples

Inputs and reference output of `ETDAC_featuring.py` (frozen in `tests/reference/`), the numerical reference of 0.1.0 (ADR 0001).

| File | Content |
|------|---------|
| `conditions_etdac_1.txt` | Conditions: residues PHE and TYR, core atoms C, X-ray edge K |
| `list_20pdb_files_1.txt` | Sample hashes `f000`-`f019` and their structure files, relative to this folder |
| `pdb_arch/pi_pi/` | The 20 structures (two capped residues each, 45 atoms) |
| `data_etdac_matrix_pi.h5` | ETDAC matrices written by qm_etdac_calculator 1.2.1 (provenance in its file attributes) |
| `reference/data_etdac_features_pi.h5` | Output of `ETDAC_featuring.py` run in this folder |

Each sample has 45 nodes (9 node features), 810 edges (18 core atoms x 45 atoms) and 6 edge features. Outputs are compared by value, never byte for byte (ADR 0002).
