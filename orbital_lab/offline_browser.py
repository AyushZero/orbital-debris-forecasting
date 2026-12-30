"""Run the local Chrome workflows using a disposable artificial Live Earth catalogue."""
from datetime import datetime, timezone
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from threading import Thread
from unittest.mock import patch
import torch
from sgp4.api import Satrec
from sgp4.exporter import export_omm
from orbital_lab import catalog, live, server
from orbital_lab.engine import PORTABLE


def population():
    sat = Satrec.twoline2rv(*json.loads(Path('examples/orbit.json').read_text())['tle'][0])
    sat.intldesg='00001A'
    row=export_omm(sat,'Artificial')
    row['EPOCH']=datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%S.%f')
    names=['ISS fixture','Telescope','STARLINK fixture','GPS fixture']
    return [dict(row,NORAD_CAT_ID=ident,OBJECT_NAME=names[i] if i<len(names) else 'Artificial',
                 MEAN_ANOMALY=(row['MEAN_ANOMALY']+i*.3)%360)
            for i,ident in enumerate([25544,20580,*range(100000,101100)])]


def main():
    torch.set_num_threads(1)
    with TemporaryDirectory() as folder, patch.object(catalog,'CACHE',Path(folder)), \
         patch.object(catalog,'fetch',population), patch.object(live,'indian_ids',lambda rows:{'100001'}), \
         server.ThreadingHTTPServer(('127.0.0.1',0),server.Handler) as http:
        Thread(target=http.serve_forever,daemon=True).start()
        try:
            for prefix in ('operations_', 'demo_', 'custom_', 'live_', '', 'exposure_'):
                subprocess.run(['node',f'orbital_lab/{prefix}browser_test.cjs',str(http.server_port),
                                'portable' if PORTABLE else 'development',
                                'offline-live'],check=True)
        finally:
            http.shutdown()
            live.population.cache_clear()


if __name__=='__main__':
    main()
