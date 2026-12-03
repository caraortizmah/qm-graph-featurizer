"""
Graph featurizer for X-ray absorption charge-transfer data.

Turns pairs of interacting amino acids (structures) and their electron transition decomposition
atomic contribution (ETDAC) matrices, written by qm-etdac-calculator, into graphs: node
features, an edge list and edge features per sample, in HDF5 (https://doi.org/10.1039/D4CP04615C).
"""

__version__ = "0.1.0"
__author__ = "Carlos A. Ortiz-Mahecha"
