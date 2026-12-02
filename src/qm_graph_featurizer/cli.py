"""
The `qm-graph-featurizer` command: one mode per kind of featurization (ADR 0003).

    qm-graph-featurizer etdac --interaction {pi,spi} --conditions F --structures F --etdac F --output F

The structure files named in the structure list are read relative to the folder where the
command runs, as in the scripts. InputError and OutputError are expected problems: one line on
stderr, exit code 1. Usage errors exit with 2 (argparse). Anything else is a program bug and
keeps its traceback.
"""

from __future__ import annotations

import argparse
import sys
from collections.abc import Iterator, Sequence
from pathlib import Path

import numpy as np

from . import __version__
from .errors import DOCS_URL, InputError, OutputError
from .features import INTERACTIONS, featurize_sample
from .inputs import InputLog, load_conditions, load_etdac_matrices, load_molecules
from .outputs import write_features_h5


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="qm-graph-featurizer",
        # Raw description: the links stay on one line each, never broken by wrapping.
        formatter_class=argparse.RawDescriptionHelpFormatter,
        description="Turn pairs of interacting amino acids and their ETDAC matrices into graph features\n"
        "(nodes, edges, edge features) in HDF5 (https://doi.org/10.1039/D4CP04615C).\n"
        "Documentation:\n"
        f"  {DOCS_URL}",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    modes = parser.add_subparsers(dest="mode", required=True, metavar="MODE")
    etdac = modes.add_parser(
        "etdac",
        help="features from structures and ETDAC matrices (qm-etdac-calculator)",
        description="Features from structures and the ETDAC matrices written by qm-etdac-calculator.",
    )
    etdac.add_argument(
        "--interaction",
        required=True,
        choices=INTERACTIONS,
        help="pi: aromatic-aromatic and aromatic-sp2; spi: sulfur-aromatic and sulfur-sp2",
    )
    etdac.add_argument("--conditions", required=True, metavar="F", help="conditions file (key: value per line)")
    etdac.add_argument("--structures", required=True, metavar="F", help="structure list (hash,structure file per line)")
    etdac.add_argument("--etdac", required=True, metavar="F", help="ETDAC matrices (.h5 from qm-etdac-calculator)")
    etdac.add_argument("--output", required=True, metavar="F", help="new .h5 file for the features (never overwritten)")
    return parser


def run_etdac(interaction: str, conditions_file: str, structures_file: str, etdac_file: str, output: str) -> None:
    """Featurize every sample of the structure list and write the features to `output`."""
    log = InputLog()
    conditions = load_conditions(log.add(conditions_file))
    molecules = load_molecules(log.add(structures_file))
    etdac = load_etdac_matrices(log.add(etdac_file))

    def samples() -> Iterator[tuple[str, str, np.ndarray, np.ndarray, np.ndarray]]:
        for sample_hash, pdb_file in molecules:
            key = f"sample_{sample_hash}"
            if key not in etdac:
                raise InputError(f"sample {sample_hash!r} of {structures_file!r} has no ETDAC matrix in {etdac_file!r}")
            log.add(pdb_file)
            nodes, edge_list, edges = featurize_sample(
                pdb_file, etdac[key], conditions["core_atm"], conditions["cols"], interaction
            )
            yield sample_hash, pdb_file, nodes, edge_list, edges

    write_features_h5(Path(output), conditions, samples(), log.records)


def main(argv: Sequence[str] | None = None) -> int:
    """Run the command; returns the exit code (0 success, 1 input or output problem)."""
    args = _parser().parse_args(argv)
    try:
        run_etdac(args.interaction, args.conditions, args.structures, args.etdac, args.output)
    except (InputError, OutputError) as error:
        print(f"qm-graph-featurizer: error: {error}", file=sys.stderr)
        return 1
    return 0


def run() -> int:
    """Entry point of the `qm-graph-featurizer` console script (pyproject.toml)."""
    return main()


if __name__ == "__main__":
    sys.exit(main())
