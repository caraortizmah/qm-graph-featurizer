"""Unit tests of the core (features.py) on single samples of the golden data sets."""

from __future__ import annotations

import warnings

import pytest
from rdkit import Chem

from conftest import DATA_DIR
from qm_graph_featurizer.features import get_sp2_noaromatic_index

# sp2 selection of the first sample of each data set, as the scripts compute it:
# pi_pi f000 (Phe-Tyr): N, C, O of each residue, and the hydroxyl O of Tyr (33);
# pi_s f000 (Met-Trp): N, C, O of each residue.
SP2_CASES = [
    ("pi_pi/pdb_arch/pi_pi/1444Z_F103.I_Y161.I.capH.pdb", [0, 2, 3, 22, 24, 25, 33]),
    ("pi_s/pdb_arch/pi_s/1446Z_M17.I_W31.I.capH.pdb", [0, 2, 3, 19, 21, 22]),
]


@pytest.mark.parametrize(("pdb_file", "expected"), SP2_CASES)
def test_sp2_selection_is_unchanged_and_warning_free(pdb_file: str, expected: list[int]) -> None:
    """D3: the selection stays the same, without the deprecated `~` on a bool (removed in Python 3.16)."""
    mol = Chem.MolFromPDBFile(str(DATA_DIR / pdb_file), removeHs=False)
    with warnings.catch_warnings():
        warnings.simplefilter("error", DeprecationWarning)
        selected = get_sp2_noaromatic_index(mol)
    assert selected.tolist() == expected
