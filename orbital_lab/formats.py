"""Restricted, explicit import profiles. Never interpret uploaded content as code."""
import csv
import io
import json
import re
import numpy as np
from sgp4.api import Satrec, WGS72
from sgp4 import omm
from sgp4.io import verify_checksum

from orbital_lab.catalog import BLOCKED, eligible
from orbital_lab.operations import stamp, utc_stamp

COLUMNS='epoch_utc,x_km,y_km,z_km,vx_km_s,vy_km_s,vz_km_s'.split(',')


def pairs(lines):
    return [tuple(part.strip() for part in line.split('=',1)) for line in lines if '=' in line]


def state_doc(times,rows,source):
    if not 1<=len(times)<=360 or any(len(row)!=6 for row in rows):
        raise ValueError('Supply 1–360 Cartesian states')
    a=np.asarray(rows,float)
    if not np.isfinite(a).all():raise ValueError('Nonfinite Cartesian state')
    doc=dict(format='odyssey/2',title=source,epoch_utc=stamp(times[0]),frame='TEME',
             kind='incoming',position_km=rows[0][:3],velocity_km_s=rows[0][3:])
    if len(times)>1:
        doc['samples']=[[round(t-times[0],6),*r] for t,r in zip(times,rows)]
        from orbital_lab.operations import sampled
        sampled(doc)
    return doc


def gp(sat):
    err,p,v=sat.sgp4(sat.jdsatepoch,sat.jdsatepochF)
    if err or not np.isfinite([p,v]).all():raise ValueError('Invalid GP state')
    utc=(sat.jdsatepoch-2440587.5+sat.jdsatepochF)*86400
    doc=state_doc([utc],[list(p)+list(v)],'GP epoch state')
    doc.update(kind='update',id=str(sat.satnum))
    return doc


def cdm(lines):
    items=pairs(lines)
    ids=[v for k,v in items if k=='OBJECT_DESIGNATOR']
    if len(ids)!=2 or any(not re.fullmatch(r'[A-Za-z0-9.-]{1,32}',i) for i in ids):
        raise ValueError('Expected two CDM object designators')
    def field(key):
        values=[v for k,v in items if k==key]
        if len(values)!=1:raise ValueError('Expected one '+key)
        return values[0]
    epoch=utc_stamp(field('TCA').removesuffix('Z')+'Z')
    value=field('MISS_DISTANCE').split()
    if not value or (len(value)>1 and value[1:]!=['[m]']):raise ValueError('Expected CDM distance in metres')
    miss=float(value[0])
    if not np.isfinite(miss) or miss<0:raise ValueError('Invalid CDM distance')
    return dict(format='cdm-review',tca=stamp(epoch),objects=ids,miss_m=miss)


def normalize(text):
    if not isinstance(text,str) or not 0<len(text)<=60000:raise ValueError('Invalid document size')
    raw=text.lstrip('\ufeff').strip()
    lines=[s.strip() for s in raw.splitlines() if s.strip() and not s.strip().startswith('COMMENT')]
    if not lines:raise ValueError('Empty file')
    if any(i in raw for i in BLOCKED):raise ValueError('Excluded population')
    if lines[0].startswith('CCSDS_CDM_VERS'):
        return cdm(lines)
    if lines[0].startswith('CCSDS_OEM_VERS'):
        meta=dict(pairs(lines))
        if lines.count('META_START')!=1 or lines.count('META_STOP')!=1 or 'COVARIANCE_START' in lines:
            raise ValueError('Use one OEM segment without covariance')
        if (meta.get('CENTER_NAME','').upper(),meta.get('REF_FRAME'),meta.get('TIME_SYSTEM'))!=('EARTH','TEME','UTC'):
            raise ValueError('Only Earth TEME UTC state vectors supported')
        rows=[v.split() for v in lines[lines.index('META_STOP')+1:]]
        if len(rows)<2:raise ValueError('Provide at least two OEM samples')
        return state_doc([utc_stamp(r[0].removesuffix('Z')+'Z') for r in rows],
                         [list(map(float,r[1:])) for r in rows],'OEM samples')
    if len(lines) in (2,3) and lines[-2].startswith('1 ') and lines[-1].startswith('2 '):
        a,b=lines[-2:]
        if len(a)!=69 or len(b)!=69 or a[2:7]!=b[2:7] or not a[-1].isdigit() or not b[-1].isdigit():
            raise ValueError('Invalid TLE pair')
        verify_checksum(a,b)
        if not a[9:14].isdigit() or any(a[9:14]==s[2:].replace('-','') for s in BLOCKED):
            raise ValueError('Excluded or unknown TLE launch')
        return gp(Satrec.twoline2rv(a,b,WGS72))
    if lines[0].split(',')==COLUMNS:
        rows=list(csv.reader(io.StringIO(raw)))[1:]
        if not rows or any(len(row)!=7 for row in rows):raise ValueError('Expected seven CSV fields')
        return state_doc([utc_stamp(r[0]) for r in rows],[list(map(float,r[1:])) for r in rows],'CSV samples')
    if lines[0].startswith('CCSDS_OMM_VERS'):
        doc=dict(pairs(lines))
    elif 'NORAD_CAT_ID' in lines[0] and not raw.startswith(('{','[')):
        rows=list(csv.DictReader(io.StringIO(raw)))
        if len(rows)!=1:raise ValueError('Expected one GP record')
        doc=rows[0]
    else:
        doc=json.loads(raw)
        if isinstance(doc,list) and len(doc)==1:doc=doc[0]
    if not isinstance(doc,dict):raise ValueError('Expected one object')
    if 'NORAD_CAT_ID' in doc:
        for key,expected in [('REF_FRAME','TEME'),('TIME_SYSTEM','UTC'),('CENTER_NAME','EARTH'),('MEAN_ELEMENT_THEORY','SGP4')]:
            if str(doc.get(key,expected)).upper()!=expected:raise ValueError('Incompatible GP metadata')
        if not eligible(doc):raise ValueError('Unsupported GP population')
        sat=Satrec()
        try:
            row=dict(doc)
            row['EPOCH']=stamp(utc_stamp(row['EPOCH'].removesuffix('Z')+'Z')).removesuffix('Z')
            if '.' not in row['EPOCH']:row['EPOCH']+='.000000'
            omm.initialize(sat,row,WGS72)
        except (KeyError,AttributeError,OverflowError,TypeError) as err:
            raise ValueError('Incomplete GP record') from err
        return gp(sat)
    if doc.get('format') not in ('odyssey/1','odyssey/2'):
        raise ValueError('Use Odyssey JSON, TEME state CSV, TLE, OMM, OEM or CDM')
    return doc
