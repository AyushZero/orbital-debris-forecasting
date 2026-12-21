"""Published Vallado cases bundled with the installed validation package."""
from pathlib import Path
from research.native_elements import torch,initial,mean,coefficients,decode


def check():
    import sgp4
    root=Path(sgp4.__file__).parent
    lines=(root/"SGP4-VER.TLE").read_text().splitlines()
    groups={}
    for i,line in enumerate(lines):
        if line.startswith("1 "):
            groups.setdefault(int(line[2:7]),[]).append(lines[i:i+2])
    pairs,days,expected=[],[],[]
    for line in (root/"tcppver.out").read_text().splitlines():
        if "xx" in line:
            pair=groups[int(line.split()[0])].pop(0)
            continue
        if float(pair[1][52:63])<=6.4:
            continue
        t,*state=map(float,line.split()[:7])
        pairs.append(pair)
        days.append(t/1440)
        expected.append(state)
    s=initial(pairs)
    p,v,ok=decode(mean(s,s.new_tensor(days),coefficients(s)))
    delta=torch.cat([p,v],1)-s.new_tensor(expected)
    return len(set(pair[0] for pair in pairs)),len(pairs),int(ok.sum()),float(delta[:,:3].norm(dim=1).max()),float(delta[:,3:].norm(dim=1).max())


if __name__=="__main__":
    print(check())
