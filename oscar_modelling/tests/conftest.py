"""Allow these tests to run from either the team root or the modelling folder."""
from pathlib import Path
import sys

MODELLING_ROOT = str(Path(__file__).resolve().parents[1])
if MODELLING_ROOT not in sys.path:
    sys.path.insert(0, MODELLING_ROOT)
