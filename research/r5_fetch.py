"""Pin and verify binary CARA input fixtures. Never replace existing files."""
import hashlib,json
from urllib.request import urlopen
from urllib.parse import quote
from research.r5_encounters import OUT,URL

def main():
    inputs={'Foster.m':'DistributedMatlab/ProbabilityOfCollision/UnitTests/Pc2D_Foster_UnitTest.m'}
    base='DataFiles/AlfanoInputData/Alfano_2009_Test_Cases/'
    inputs['alfano.xlsx']=base+'Alfano_2009_Supplementary_Data.xlsx'
    inputs.update({f'case{i}.xls':base+f'Case{i} data at TCA.xls' for i in range(1,12)})
    OUT.mkdir(exist_ok=True)
    hashes={}
    for name,path in inputs.items():
        dest=OUT/name
        if not dest.exists():
            with urlopen(URL+quote(path),timeout=45) as f:data=f.read()
            with dest.open('xb') as f:f.write(data)
        hashes[name]=hashlib.sha256(dest.read_bytes()).hexdigest()
    manifest=OUT/'inputs.json'
    if manifest.exists():
        assert hashes==json.loads(manifest.read_text())
    else:
        with manifest.open('x') as f:json.dump(hashes,f,indent=2)

if __name__=='__main__':main()
