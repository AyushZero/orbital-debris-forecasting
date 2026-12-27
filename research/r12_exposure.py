"""Index explicit IDs in historical result manifests, conservative family exclusion."""
from research.r12_inventory import *
from concurrent.futures import ThreadPoolExecutor
keys={'id','norad','norad_cat_id','object_id','satnum','catalog_id','norad_id','fragment','sat_id'}
def audit(folder):
    seen=defaultdict(set)
    count=Counter()
    for base,_,files in os.walk(folder):
        for f in files:
            p=Path(base)/f
            if p.suffix not in {'.csv','.json','.jsonl'}: continue
            try:
                if p.suffix=='.csv':
                    with p.open(encoding='utf-8-sig') as src:
                        lines=csv.reader(src)
                        header=next(lines,[])
                        cols=[i for i,k in enumerate(header) if k.lower() in keys]
                        if not cols:
                            count['other']+=1
                            continue
                        found={r[k] for r in lines for k in cols if k<len(r)}
                else:
                    raw=p.read_bytes()
                    found={i.decode() for i in re.findall(rb'(?i)"(?:id|norad|norad_cat_id|object_id|satnum|catalog_id|norad_id|fragment|sat_id)"\s*:\s*"?(\d{4,6})\b',raw)}
                    for seq in re.findall(rb'"(?:ids|train_ids|test_ids|validation_ids|blocked)"\s*:\s*\[([0-9",\s]*)\]',raw):
                        found.update(i.decode() for i in re.findall(rb'\d{4,6}',seq))
                    if f=="blocked.json": found.update(json.loads(raw))
                count["read"]+=1
                for k in found & cat.keys(): seen[k].add(p.name)
            except (OSError,ValueError,csv.Error): count["errors"]+=1
    return [dict(study=folder.name,id=k,launch=cat[k],example=sorted(v)[0]) for k,v in sorted(seen.items())],dict(study=folder.name,**{k:count[k] for k in ('read','other','errors')},ids=len(seen))

if __name__=='__main__':
    cat={r["NORAD_CAT_ID"]:r["INTLDES"][:8] for r in csv.DictReader((RAW/"satcat.csv").open()) if r["OBJECT_TYPE"]=="DEBRIS"}
    with ThreadPoolExecutor(6) as ex:
        pairs=list(ex.map(audit,sorted(p for p in ROOT.iterdir() if p.is_dir() and p!=OUT)))
    csvout("exposure.csv",sum([a for a,b in pairs],[]))
    csvout("sources.csv",[b for a,b in pairs])
