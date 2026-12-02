# Golden data set: pi-S (Met-Trp), 20 samples

Inputs and reference output of `ETDAC_sfeaturing.py` (frozen in `tests/reference/`), the numerical reference of 0.1.0 (ADR 0001).

| File | Content |
|------|---------|
| `conditions_etdac_2.txt` | Conditions: residues MET and TRP, core atoms S, X-ray edge L |
| `list_20pdb_files_2.txt` | Sample hashes `f000`-`f019` and their structure files, relative to this folder |
| `pdb_arch/pi_s/` | The 20 structures (two capped residues each, 45 atoms) |
| `data_etdac_matrix_spi.h5` | ETDAC matrices written by qm_etdac_calculator 1.2.1 (provenance in its file attributes) |
| `reference/data_etdac_features_spi.h5` | Output of `ETDAC_sfeaturing.py` run in this folder |

Each sample has 45 nodes (9 node features), 45 edges (1 core atom x 45 atoms) and 6 edge features. Outputs are compared by value, never byte for byte (ADR 0002).
