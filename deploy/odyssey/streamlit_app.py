"""Private Community Cloud entry point. Serve only the portable simulator."""
import json
import os
from pathlib import Path
import logging

for key in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'):
    os.environ[key] = '1'

import streamlit as st
import streamlit.components.v1 as components
import torch
from orbital_lab.engine import PORTABLE
from orbital_lab.server import calculate, ENDPOINTS

if not PORTABLE:
    raise RuntimeError('Use the portable package for hosting')
torch.set_num_threads(1)
st.set_page_config(page_title='Odyssey', layout='wide', initial_sidebar_state='collapsed')
st.markdown("""<style>
[data-testid="stMainBlockContainer"] {padding: 3.7rem 0 0; max-width:none;}
iframe[title$="odyssey"] {height:calc(100dvh - 4rem)!important;display:block;}
</style>""", unsafe_allow_html=True)
view = components.declare_component('odyssey', path=str(Path(__file__).parent/'orbital_lab/web'))


def process():
    req = st.session_state.get('globe')
    if not isinstance(req, dict):
        return
    ident = req.get('id')
    if not isinstance(ident, str) or len(ident)>80:
        return
    try:
        path, body = req['path'], req['body']
        if path not in ENDPOINTS or not isinstance(body,str) or len(body.encode())>65536:
            raise ValueError
        # A retry can reuse only this session's identical last request.
        key = (ident, path, body)
        if st.session_state.get('last_request') == key and 'reply' in st.session_state:
            return
        result = calculate(path, json.loads(body))
        status = 200
    except (ValueError, KeyError, TypeError, IndexError, ArithmeticError, RecursionError) as error:
        status, result = 400, b'{"error":"Check scenario inputs or catalogue availability."}'
        if path=='/run' and isinstance(error, ValueError):
            safe = {'hours must be between 1 and 24', 'Unknown settings', 'Invalid event settings',
                    'Event target must match a satellite ID', 'Supply one to eight satellites',
                    'Select inertial or RTN coordinates', 'Specify a nonzero release axis',
                    'Satellite bodies overlap at the initial epoch',
                    'Insufficient ejecta mass for resolved fragments',
                    'Use nonzero separation and an energy cap covering separation plus recoil'}
            if str(error) in safe:
                result = json.dumps({'error':str(error)}).encode()
    except Exception:
        logging.exception('Simulation failed')
        status, result = 503, b'{"error":"Simulation unavailable. Please retry."}'
    st.session_state.last_request = (ident, req.get('path'), req.get('body')) if status == 200 else None
    st.session_state.reply = dict(id=ident, status=status, payload=result)


view(key='globe', on_change=process, default=None, **st.session_state.get('reply', {}))
