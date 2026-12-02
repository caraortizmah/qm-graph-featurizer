"""
Reading the inputs of a run: the conditions file, the structure list, the ETDAC matrices.

Every file read is recorded with its SHA-256 for the provenance of the output (ADR 0002).
The readers keep the behaviour of the scripts (ADR 0001), including the temporary
conditions parser below.
"""

from __future__ import annotations

import hashlib
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import h5py
import numpy as np
import pandas as pd

from .errors import InputError


@dataclass
class InputRecord:
    """One file read by the run: its path as given and the SHA-256 of its bytes."""

    path: str
    sha256: str


@dataclass
class InputLog:
    """The files read by a run, in read order (ADR 0002)."""

    records: list[InputRecord] = field(default_factory=list)

    def add(self, path: str | Path) -> Path:
        """Check that `path` is a file, record its SHA-256 and return it as a Path."""
        file = Path(path)
        if not file.is_file():
            raise InputError(f"input file not found: {str(path)!r}")
        self.records.append(InputRecord(path=str(path), sha256=hashlib.sha256(file.read_bytes()).hexdigest()))
        return file


def load_conditions(conditions_file: Path) -> dict[str, Any]:
    """
    Read the conditions of a run, one `key: value` per line, into a dictionary.

    Temporary conditions parser: the values are evaluated with eval(), as in the scripts
    (e.g. `np.array([0, 1, 2])`). Replaced by a strict parser in a later release
    (docs/project-state.md, Future, Hardening). Only use conditions files you trust.
    """
    parameters: dict[str, Any] = {}
    with open(conditions_file, encoding="utf-8") as params:
        for param in params:
            param = param.strip()
            parameters[param.split(":")[0].strip()] = eval(param.split(":")[1].strip())  # noqa: S307
    return parameters


def load_molecules(file_list: Path) -> np.ndarray:
    """Return the (hash, structure file) pairs of a structure list, one `hash,path` per line."""
    pdbs_data = []
    with open(file_list, encoding="utf-8") as listpdb:
        for pdb_file in listpdb:
            pdb_file = pdb_file.strip()
            pdbs_data.append(np.array(pdb_file.split(",")))
    return np.array(pdbs_data, dtype=h5py.string_dtype(encoding="utf-8"))


def load_etdac_matrices(h5file: Path) -> dict[str, pd.DataFrame]:
    """Read every ETDAC matrix (group `sample_<hash>`) of a qm-etdac-calculator file."""
    data = {}
    with h5py.File(h5file, "r") as mol:
        for group_name in mol.keys():
            group = mol[group_name]
            df = pd.DataFrame.from_records(group["ETDAC_matrix"][:])
            df = df.set_index(group.attrs["index_name"])
            df.columns.name = group.attrs["column_name"]
            data[group_name] = df
    return data
