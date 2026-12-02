"""Shared test helpers: the golden data sets, a reader for feature files and a value comparison.

Feature files are compared by value, never byte for byte: provenance attributes and the
HDF5 layout differ between runs (ADR 0002).
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import h5py
import numpy as np

DATA_DIR = Path(__file__).parent / "data"

PROVENANCE_KEYS = ("program", "program_version", "created_utc", "input_files")


@dataclass(frozen=True)
class GoldenSet:
    """One committed data set: its folder, the inputs of a run and the reference output."""

    interaction: str
    folder: Path
    conditions: str
    structures: str
    etdac: str
    reference: Path


GOLDEN_SETS = {
    "pi": GoldenSet(
        interaction="pi",
        folder=DATA_DIR / "pi_pi",
        conditions="conditions_etdac_1.txt",
        structures="list_20pdb_files_1.txt",
        etdac="data_etdac_matrix_pi.h5",
        reference=DATA_DIR / "pi_pi" / "reference" / "data_etdac_features_pi.h5",
    ),
    "spi": GoldenSet(
        interaction="spi",
        folder=DATA_DIR / "pi_s",
        conditions="conditions_etdac_2.txt",
        structures="list_20pdb_files_2.txt",
        etdac="data_etdac_matrix_spi.h5",
        reference=DATA_DIR / "pi_s" / "reference" / "data_etdac_features_spi.h5",
    ),
}


@dataclass
class FeatureFile:
    """The content of a feature file: file attributes and one entry per sample group."""

    attrs: dict[str, Any]
    samples: dict[str, dict[str, Any]]


def read_features_h5(path: Path) -> FeatureFile:
    """Read every group `sample_<hash>` (datasets and attributes) and the file attributes."""
    with h5py.File(path, "r") as f:
        attrs = {key: f.attrs[key] for key in f.attrs}
        samples = {}
        for group_name in f:
            group = f[group_name]
            samples[group_name] = {
                "Node_features": group["Node_features"][()],
                "Edge_list": group["Edge_list"][()],
                "Edge_features": group["Edge_features"][()],
                "attrs": {key: group.attrs[key] for key in group.attrs},
            }
    return FeatureFile(attrs=attrs, samples=samples)


def _same_attr(a: Any, b: Any) -> bool:
    return bool(np.array_equal(np.asarray(a), np.asarray(b)))


def assert_features_equal(actual: FeatureFile, expected: FeatureFile, rtol: float = 1e-12, atol: float = 1e-15) -> None:
    """Same samples in the same order, same attributes, same arrays (edge features within tolerance)."""
    assert list(actual.samples) == list(expected.samples), "sample groups differ (or their order)"
    for key, value in expected.attrs.items():
        assert key in actual.attrs, f"file attribute {key!r} missing"
        assert _same_attr(actual.attrs[key], value), f"file attribute {key!r} differs"
    for name, exp in expected.samples.items():
        act = actual.samples[name]
        for key, value in exp["attrs"].items():
            assert key in act["attrs"], f"{name}: attribute {key!r} missing"
            assert _same_attr(act["attrs"][key], value), f"{name}: attribute {key!r} differs"
        for dataset in ("Node_features", "Edge_list"):
            assert act[dataset].shape == exp[dataset].shape, f"{name}/{dataset}: shape"
            np.testing.assert_array_equal(act[dataset], exp[dataset], err_msg=f"{name}/{dataset}")
        assert act["Edge_features"].shape == exp["Edge_features"].shape, f"{name}/Edge_features: shape"
        np.testing.assert_allclose(
            act["Edge_features"], exp["Edge_features"], rtol=rtol, atol=atol, err_msg=f"{name}/Edge_features"
        )


def folder_snapshot(folder: Path) -> dict[str, float]:
    """Every file under `folder` with its modification time, to check a run leaves the data untouched."""
    return {str(p.relative_to(folder)): p.stat().st_mtime for p in sorted(folder.rglob("*")) if p.is_file()}
