"""Automatic splitting of binary records for lossless compression."""

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"                # test files, created by the scripts in prepare/
BINARYINFERNO = ROOT / "external" / "binaryinferno"     # clone of the original repository
