"""Strict four-ID scan using the same checksum and conflict policy as precise GP."""
from research import precise_gp
from research.passive_fetch import IDS
from pathlib import Path

if __name__=='__main__':
    precise_gp.run(IDS,Path('results/passive-gp-v1'))
