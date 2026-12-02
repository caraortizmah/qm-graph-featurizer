"""
Writing the features of all samples into one HDF5 file, with provenance (ADR 0002).

Layout as written by the scripts: the conditions as file attributes; one group
`sample_<hash>` per sample with the datasets Node_features, Edge_list and Edge_features
(gzip) and the attributes `name` (structure file) and `hash`. Added: the provenance
attributes `program`, `program_version`, `created_utc` and `input_files`. An existing file
is never overwritten.
"""

from __future__ import annotations

import json
from collections.abc import Iterable, Mapping
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import h5py
import numpy as np

from . import __version__
from .errors import OutputError
from .inputs import InputRecord

PROGRAM = "qm_graph_featurizer"


def provenance(inputs: Iterable[InputRecord]) -> dict[str, str]:
    """The provenance attributes for a result made from `inputs`."""
    return {
        "program": PROGRAM,
        "program_version": __version__,
        "created_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "input_files": json.dumps([{"path": r.path, "sha256": r.sha256} for r in inputs], ensure_ascii=True),
    }


def write_features_h5(
    path: Path,
    conditions: Mapping[str, Any],
    samples: Iterable[tuple[str, str, np.ndarray, np.ndarray, np.ndarray]],
    inputs: Iterable[InputRecord],
) -> None:
    """
    Write the samples (hash, structure file, node features, edge list, edge features) to a new file.

    The provenance is written once all samples are written, so it lists every file read.
    If writing fails, the incomplete file is removed.

    Raises:
        OutputError: `path` already exists.
    """
    try:
        file = h5py.File(path, "x")  # "x": fails if the file exists; never overwrites
    except FileExistsError:
        raise OutputError(f"output file {str(path)!r} already exists; it is never overwritten") from None
    try:
        with file as f:
            for key, value in conditions.items():
                f.attrs[key] = value
            for sample_hash, name, node_feats, edge_list, edge_feats in samples:
                group = f.create_group(f"sample_{sample_hash}")
                group.create_dataset("Node_features", data=node_feats, compression="gzip")
                group.create_dataset("Edge_list", data=edge_list, compression="gzip")
                group.create_dataset("Edge_features", data=edge_feats, compression="gzip")
                group.attrs["name"] = name
                group.attrs["hash"] = sample_hash
            f.attrs.update(provenance(inputs))
    except BaseException:
        Path(path).unlink(missing_ok=True)
        raise
