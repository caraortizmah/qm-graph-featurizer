"""
The core: node features, edge list and edge features of one sample (two interacting residues).

Ported from the scripts `ETDAC_featuring.py` (interaction "pi") and `ETDAC_sfeaturing.py`
(interaction "spi"), frozen in tests/reference/. The calculation is unchanged (ADR 0001),
including its two pending questions: the cross-feature flags are written at positions within
the selected edges, and the ETDAC matrix is matched to the edges by position only.

Node features (columns of Node_features), per atom:
    C, N, O, H, S (element), core (atom is a row of the ETDAC matrix), virtual (atom is a
    column of the ETDAC matrix), aa_1, aa_2 (residue of the first atom, or the other one).
Edges: every core atom (chosen by element, `core_atm` in the conditions) to every atom,
    self-edges included.
Edge features (columns of Edge_features), per edge:
    0 ETDAC value, 1 normalised distance, 2 and 3 interaction categories, 4 and 5 cross-feature
    flags (ETDAC value above 0.05 and 0.07 of the sample's maximum). Categories: "pi" aromatic-
    aromatic and aromatic-sp2; "spi" sulfur-aromatic and sulfur-sp2.
"""

from __future__ import annotations

from collections.abc import Callable

import numpy as np
import pandas as pd
from ase import Atoms
from ase.io import read
from rdkit import Chem

INTERACTIONS = ("pi", "spi")

# ----- Node features -----


def pandas_molecule(file_name: str) -> pd.DataFrame:
    """Read a PDB file into a table: atom (element), residue, x, y, z."""
    atoms = read(file_name, format="proteindatabank")
    atoms_pdb = pd.DataFrame(
        {
            "atom": atoms.get_chemical_symbols(),
            "residue": atoms.get_array("residuenames") if "residuenames" in atoms.arrays else None,
            "x": atoms.positions[:, 0],
            "y": atoms.positions[:, 1],
            "z": atoms.positions[:, 2],
        }
    )
    atoms_pdb["residue"] = atoms_pdb["residue"].str.strip()
    return atoms_pdb


def atom_categorical_feat(pandas_mol: pd.DataFrame) -> pd.DataFrame:
    """Append one binary column per element, in the order C, N, O, H, S."""
    pandas_mol["C"] = (pandas_mol["atom"].eq("C")).astype(int)
    pandas_mol["N"] = (pandas_mol["atom"].eq("N")).astype(int)
    pandas_mol["O"] = (pandas_mol["atom"].eq("O")).astype(int)
    pandas_mol["H"] = (pandas_mol["atom"].eq("H")).astype(int)
    pandas_mol["S"] = (pandas_mol["atom"].eq("S")).astype(int)
    return pandas_mol


def byindex_atom_categorical_feat(pandas_mol: pd.DataFrame, feat_name: str, index_array: np.ndarray) -> pd.DataFrame:
    """Append a binary column `feat_name`: 1 where the atom's index is in `index_array`."""
    pandas_mol[feat_name] = pandas_mol.index.isin(index_array).astype(int)
    return pandas_mol


def two_aa_categorical_feat(pandas_mol: pd.DataFrame) -> pd.DataFrame:
    """Append aa_1 (residue of the first atom) and aa_2 (the other residue); two residues only."""
    pandas_mol["aa_1"] = (pandas_mol["residue"] == pandas_mol["residue"].iloc[0]).astype(int)
    pandas_mol["aa_2"] = (pandas_mol["residue"] != pandas_mol["residue"].iloc[0]).astype(int)
    return pandas_mol


def node_features(pdb_file: str, etdac: pd.DataFrame, cols: list[str]) -> np.ndarray:
    """The node features of one sample: element, core, virtual and residue columns."""
    nodes = two_aa_categorical_feat(
        byindex_atom_categorical_feat(
            byindex_atom_categorical_feat(
                atom_categorical_feat(pandas_molecule(pdb_file)),
                "core",
                etdac.index.values.astype(int),
            ),
            "virtual",
            etdac.columns.values.astype(int),
        )
    )
    return np.array(nodes.drop(columns=cols))


# ----- Edge list and distances -----


def corexvirt_edge_feature(atoms: Atoms, core_atm: str) -> tuple[np.ndarray, np.ndarray]:
    """
    Edges from every core atom (element `core_atm`) to every atom, self-edges included.

    Returns the edge list, shape (2, n_core * n_atoms) (first row: begin, second row: end),
    and the distances of these edges in the same order.
    """
    core = np.where(np.array([1 if atom == core_atm else 0 for atom in atoms.get_chemical_symbols()]))[0]
    virtual = np.where(np.array([1 for atom in atoms.get_chemical_symbols()]))[0]
    rows = np.repeat(core, len(virtual))
    cols = np.tile(virtual, len(core))
    edge_list = np.vstack([rows, cols])
    pairwise_feat = atoms.get_all_distances()[rows, cols]
    return (edge_list, pairwise_feat)


# ----- Interaction categories -----


def get_nondiagonals_connectivity(group_1: np.ndarray, group_2: np.ndarray) -> np.ndarray:
    """All pairs (a, b) with a in group_1 and b in group_2, as an array of shape (n, 2)."""
    return np.column_stack([np.repeat(group_1, len(group_2)), np.tile(group_2, len(group_1))])


def _aromatic_atoms(mol: Chem.Mol, fragment: np.ndarray) -> np.ndarray:
    return np.intersect1d(np.array([aa.GetIdx() for aa in mol.GetAromaticAtoms()]), fragment)


def _sulfur_atoms(mol: Chem.Mol, fragment: np.ndarray) -> np.ndarray:
    return np.array([idx for idx in fragment if mol.GetAtomWithIdx(int(idx)).GetSymbol() == "S"], dtype=int)


def get_sp2_noaromatic_index(mol: Chem.Mol) -> np.ndarray:
    """
    Sorted indices of the sp2, non-aromatic C and O atoms, plus every sp3 N.

    The sp3 N stands for the N of the peptide bond, which is not detected as sp2 in isolated
    amino acids; consider this before using the function on other molecules.
    """
    return np.sort(
        np.concatenate(
            (
                np.array(
                    [
                        b.GetIdx()
                        for b in mol.GetAtoms()
                        if (b.GetHybridization() == Chem.HybridizationType().SP3) & (b.GetAtomicNum() == 7)
                    ]
                ),
                np.array(
                    [
                        b.GetIdx()
                        for b in mol.GetAtoms()
                        if (b.GetHybridization() == Chem.HybridizationType().SP2)
                        & ((b.GetAtomicNum() == 6) | (b.GetAtomicNum() == 8))
                        & (not b.GetIsAromatic())
                    ]
                ),
            ),
            axis=0,
        )
    )


def get_aro_aro_pairlist(mol: Chem.Mol, fragments: list[np.ndarray]) -> np.ndarray:
    """Pairs between the aromatic atoms of the two residues."""
    return get_nondiagonals_connectivity(_aromatic_atoms(mol, fragments[0]), _aromatic_atoms(mol, fragments[1]))


def get_aro_sp2_pairlist(mol: Chem.Mol, fragments: list[np.ndarray]) -> np.ndarray:
    """Pairs between the aromatic atoms of one residue and the sp2 atoms of the other."""
    sp2_1 = np.intersect1d(get_sp2_noaromatic_index(mol), fragments[0])
    sp2_2 = np.intersect1d(get_sp2_noaromatic_index(mol), fragments[1])
    aro_sp2_list1 = get_nondiagonals_connectivity(_aromatic_atoms(mol, fragments[0]), sp2_2)
    aro_sp2_list2 = get_nondiagonals_connectivity(_aromatic_atoms(mol, fragments[1]), sp2_1)
    return np.concatenate((aro_sp2_list1, aro_sp2_list2), axis=0)


def get_s_aro_pairlist(mol: Chem.Mol, fragments: list[np.ndarray]) -> np.ndarray:
    """Pairs between the sulfur atoms of one residue and the aromatic atoms of the other."""
    s_aro_list1 = get_nondiagonals_connectivity(_sulfur_atoms(mol, fragments[0]), _aromatic_atoms(mol, fragments[1]))
    s_aro_list2 = get_nondiagonals_connectivity(_sulfur_atoms(mol, fragments[1]), _aromatic_atoms(mol, fragments[0]))
    return np.concatenate((s_aro_list1, s_aro_list2), axis=0)


def get_s_sp2_pairlist(mol: Chem.Mol, fragments: list[np.ndarray]) -> np.ndarray:
    """Pairs between the sulfur atoms of one residue and the sp2 atoms of the other."""
    sp2_1 = np.intersect1d(get_sp2_noaromatic_index(mol), fragments[0])
    sp2_2 = np.intersect1d(get_sp2_noaromatic_index(mol), fragments[1])
    s_sp2_list1 = get_nondiagonals_connectivity(_sulfur_atoms(mol, fragments[0]), sp2_2)
    s_sp2_list2 = get_nondiagonals_connectivity(_sulfur_atoms(mol, fragments[1]), sp2_1)
    return np.concatenate((s_sp2_list1, s_sp2_list2), axis=0)


PairListFunction = Callable[[Chem.Mol, list[np.ndarray]], np.ndarray]

# The two interaction categories (edge feature columns 2 and 3) of each interaction.
CATEGORY_PAIRLISTS: dict[str, tuple[PairListFunction, PairListFunction]] = {
    "pi": (get_aro_aro_pairlist, get_aro_sp2_pairlist),
    "spi": (get_s_aro_pairlist, get_s_sp2_pairlist),
}


def get_pairindices_edgelist_asym(edge_list: np.ndarray, pairs: np.ndarray) -> np.ndarray:
    """Positions in `edge_list` of the edges (a, b) or (b, a) for every pair in `pairs`."""
    mask = ((edge_list[0][None] == pairs[:, 0][:, None]) & (edge_list[1][None] == pairs[:, 1][:, None])) | (
        (edge_list[1][None] == pairs[:, 0][:, None]) & (edge_list[0][None] == pairs[:, 1][:, None])
    )
    return np.where(mask.any(axis=0))[0]


def customint_edge_categorical_feat(e_feat_shape: tuple[int, ...], edge_list: np.ndarray, if_pair_list: np.ndarray) -> np.ndarray:
    """Binary edge feature: 1 on the edges that join a pair of `if_pair_list`, in either direction."""
    edge_feature = np.zeros(e_feat_shape, dtype=int)
    column_pos = get_pairindices_edgelist_asym(edge_list, if_pair_list)
    edge_feature[np.sort(column_pos.flatten())] = 1
    return edge_feature


def cross_edge_feat_inter_ct(weight_efeat: np.ndarray, cat_edge_feat: np.ndarray, dist_condition: float) -> np.ndarray:
    """
    Cross-feature flag of a category: ETDAC value above `dist_condition` times the maximum.

    Pending question 1 of ADR 0001, kept as in the scripts: the flags are written at the
    positions within the selected edges, not at the positions of the selected edges.
    """
    cr_edge_ft = np.zeros(weight_efeat.shape, dtype=int)
    thresh = weight_efeat.max() * dist_condition
    cr_edge_ft[np.where(weight_efeat[np.where(cat_edge_feat)[0]] > thresh)[0]] = 1
    return cr_edge_ft


# ----- Distance normalisation -----


def minmax_norm(array_values: np.ndarray, min: float, max: float) -> np.ndarray:  # noqa: A002
    """Min-max normalisation with the bounds given."""
    return (array_values - min) / (max - min + 1e-6)


def clip_norm(array: np.ndarray, thr_low: float, thr_up: float) -> np.ndarray:
    """
    Clip to soft bounds around [thr_low, thr_up], normalise to [0, 1], clip and normalise again.

    The lower bound is lowered by 0.039 (covalent bonds) and the upper bound raised to
    round(thr_up * 1.0416, 2) (non-covalent contacts), as in the scripts.
    """
    thr_low = thr_low - 0.039
    thr_up = np.round(thr_up * 1.0416, 2)
    return minmax_norm(np.clip(minmax_norm(np.clip(array, thr_low, thr_up), thr_low, thr_up), 0, 1), 0, 1)


# ----- One sample -----


def edge_features(
    mol: Chem.Mol, etdac: pd.DataFrame, pairwise_feat: np.ndarray, edge_list: np.ndarray, interaction: str
) -> np.ndarray:
    """
    The six edge features of one sample (module docstring), in the order of `edge_list`.

    Pending question 2 of ADR 0001, kept as in the scripts: the ETDAC matrix is flattened
    row by row and stacked next to the edges without checking that its rows and columns
    are the edges' atoms.
    """
    etdac_mol = etdac.to_numpy().ravel()
    pairwise_feat_norm = clip_norm(pairwise_feat, 0.98, 12)
    fragments = [np.array(frag) for frag in Chem.GetMolFrags(mol, asMols=False)]
    first, second = CATEGORY_PAIRLISTS[interaction]
    category_1 = customint_edge_categorical_feat(pairwise_feat.shape, edge_list, first(mol, fragments))
    category_2 = customint_edge_categorical_feat(pairwise_feat.shape, edge_list, second(mol, fragments))
    cross_feat_flag_1 = cross_edge_feat_inter_ct(etdac_mol, category_1, 0.05)
    cross_feat_flag_2 = cross_edge_feat_inter_ct(etdac_mol, category_2, 0.07)
    return np.column_stack([etdac_mol, pairwise_feat_norm, category_1, category_2, cross_feat_flag_1, cross_feat_flag_2])


def featurize_sample(
    pdb_file: str, etdac: pd.DataFrame, core_atm: str, cols: list[str], interaction: str
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Node features, edge list and edge features of one sample."""
    if interaction not in INTERACTIONS:
        raise ValueError(f"unknown interaction {interaction!r}; expected one of {INTERACTIONS}")
    nodes = node_features(pdb_file, etdac, cols)
    atoms = read(pdb_file, format="proteindatabank")
    edge_list, pairwise_feat = corexvirt_edge_feature(atoms, core_atm)
    mol = Chem.MolFromPDBFile(pdb_file, removeHs=False)
    edges = edge_features(mol, etdac, pairwise_feat, edge_list, interaction)
    return nodes, edge_list, edges
