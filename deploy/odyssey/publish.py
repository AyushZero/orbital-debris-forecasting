"""Build a private Streamlit demo from an explicit file list."""
import argparse
from pathlib import Path
import re
from shutil import copyfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
FILES = """
requirements.txt requirements-research.txt debris/__init__.py
orbital_lab/evidence.json orbital_lab/web/exposure.js
orbital_lab/web/overview.js orbital_lab/web/timeline.js orbital_lab/web/assessment.js orbital_lab/web/demos/shift.json orbital_lab/web/demos/arrival.json orbital_lab/web/demos/descent.json orbital_lab/web/demos/tank.json
tests/test_operations.py orbital_lab/web/demos/entry.json orbital_lab/web/demos/flyby.json orbital_lab/web/demos/panel.json
orbital_lab/web/demos/cone.json orbital_lab/web/demos/orbit.json tests/test_demos.py
orbital_lab/__init__.py orbital_lab/portable.json orbital_lab/followup.py
orbital_lab/web/index.html orbital_lab/web/style.css orbital_lab/web/earth.jpg
orbital_lab/web/app.js orbital_lab/web/coast.js orbital_lab/web/live.js orbital_lab/web/globe.js
examples/orbit.json examples/encounter.json examples/encounter_edge.json
examples/research_r/errors.csv tests/test_orbital_lab.py tests/test_odyssey_contacts.py
tests/test_live_earth.py tests/test_odyssey_exposure.py tests/test_custom_odyssey.py
""".split()


def package(dest):
    dest.mkdir(parents=True, exist_ok=False)
    modules = (HERE / 'modules.txt').read_text().split()
    if not all(re.fullmatch(r'(research|orbital_lab|debris)/[A-Za-z0-9_]+\.py', m) for m in modules):
        raise ValueError('Invalid module manifest')
    weights = [f'examples/research_r/{model}_{fold}.json'
               for model in ('shared','regression')
               for fold in ('both2009','cosmos1408','fengyun')]
    for name in FILES + weights + modules:
        src, target = ROOT / name, dest / name
        if src.resolve() != src:
            raise ValueError('Unexpected linked path')
        target.parent.mkdir(parents=True, exist_ok=True)
        copyfile(src, target)
    web = dest/'orbital_lab/web'
    copyfile(HERE/'bridge.js',web/'bridge.js')
    index = web/'index.html'
    html = index.read_text(encoding='utf-8').replace('href="/','href="./').replace(
        '<script type="module" src="/app.js">','<script src="./bridge.js"></script><script type="module" src="./app.js">')
    index.write_text(html,encoding='utf-8')
    globe = web/'globe.js'
    globe.write_text(globe.read_text(encoding='utf-8').replace("'/earth.jpg'","'./earth.jpg'"),encoding='utf-8')
    copyfile(HERE/'streamlit_app.py',dest/'streamlit_app.py')
    copyfile(HERE/'README.md',dest/'README.md')
    req = dest/'requirements.txt'
    cpu = 'torch @ https://download-r2.pytorch.org/whl/cpu/torch-2.9.0%2Bcpu-cp311-cp311-manylinux_2_28_x86_64.whl#sha256=add3e93ecc1eeaa6853f6a973ce60ffb3cb14ed2e80f5055e139b09385dce0a7'
    extra = dest/'requirements-research.txt'
    req.write_text(req.read_text().replace('torch==2.9.0',cpu)+extra.read_text().replace('-r requirements.txt','')+'\nstreamlit==1.69.0\n')
    extra.unlink()
    (dest/'.streamlit').mkdir()
    (dest/'.streamlit/config.toml').write_text('[theme]\nbase="dark"\n[client]\ntoolbarMode="minimal"\n')
    (dest/'.gitignore').write_text('results/\n.env*\n.venv/\n__pycache__/\n*.pyc\n.pytest_cache/\n.streamlit/secrets.toml\n*.log\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--prepare',type=Path,required=True)
    package(parser.parse_args().prepare)
