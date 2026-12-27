"""Archive-dependent frozen tests retain their original bytes and behavior."""
from pathlib import Path
import pytest


def pytest_collection_modifyitems(items):
    inputs = {
        'test_development_replay': 'cloud-bridge-v1/original.json',
        'test_full_run': 'cloud-memory-v1/both2009.json',
        'test_guard': 'r6-protocol-v1/draft.json',
    }
    for item in items:
        source = inputs.get(item.name)
        if source and item.nodeid == 'tests/test_r6_lock.py::' + item.name:
            if not (Path('results') / source).exists():
                item.add_marker(pytest.mark.skip(reason='requires local archive ' + source))
