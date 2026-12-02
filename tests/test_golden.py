"""Golden tests: the `etdac` mode reproduces the scripts' reference outputs (ADR 0001).

Each run uses a committed 20-sample data set (tests/data/pi_pi, tests/data/pi_s) and writes
into a temporary folder. The structure lists hold paths relative to their own folder, so the
run starts there, as the scripts did.
"""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

import pytest

from conftest import GOLDEN_SETS, PROVENANCE_KEYS, GoldenSet, assert_features_equal, folder_snapshot, read_features_h5


def run_etdac(golden: GoldenSet, output: Path) -> int:
    """Run `qm-graph-featurizer etdac` on a golden data set; returns the exit code."""
    from qm_graph_featurizer.cli import main

    return main(
        [
            "etdac",
            "--interaction",
            golden.interaction,
            "--conditions",
            golden.conditions,
            "--structures",
            golden.structures,
            "--etdac",
            golden.etdac,
            "--output",
            str(output),
        ]
    )


@pytest.mark.golden
@pytest.mark.parametrize("interaction", ["pi", "spi"])
def test_etdac_reproduces_reference(interaction: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    golden = GOLDEN_SETS[interaction]
    before = folder_snapshot(golden.folder)
    monkeypatch.chdir(golden.folder)
    output = tmp_path / "features.h5"

    assert run_etdac(golden, output) == 0

    assert_features_equal(read_features_h5(output), read_features_h5(golden.reference))
    assert folder_snapshot(golden.folder) == before, "the run changed the data folder"


@pytest.mark.golden
@pytest.mark.parametrize("interaction", ["pi", "spi"])
def test_etdac_records_provenance(interaction: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    from qm_graph_featurizer import __version__

    golden = GOLDEN_SETS[interaction]
    monkeypatch.chdir(golden.folder)
    output = tmp_path / "features.h5"

    assert run_etdac(golden, output) == 0

    attrs = read_features_h5(output).attrs
    assert all(key in attrs for key in PROVENANCE_KEYS)
    assert attrs["program"] == "qm_graph_featurizer"
    assert attrs["program_version"] == __version__
    assert re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z", attrs["created_utc"])

    records = json.loads(attrs["input_files"])
    structures = [line.split(",")[1] for line in Path(golden.structures).read_text().split()]
    expected_paths = [golden.conditions, golden.structures, golden.etdac, *structures]
    assert [record["path"] for record in records] == expected_paths
    for record in records:
        assert record["sha256"] == hashlib.sha256(Path(record["path"]).read_bytes()).hexdigest(), record["path"]
