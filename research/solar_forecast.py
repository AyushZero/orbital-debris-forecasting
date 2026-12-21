"""Independent solar-conditioned phase ODE forecast from GCRS Cartesian histories."""
import argparse
import json
from pathlib import Path
from research.transfer_issue import position,augment,read,torch,np
from research.arc_axis import aligned,DAY
from research.leo_forecast import check_orbit


def predict(x,days,model="solar-model"):
    x=np.asarray(x,dtype=float)
    check_orbit(x)
    if (len(x)<3 or np.any(np.diff(x[:,0])<=0) or not 7<=np.ptp(x[:,0])/DAY<=14
            or not days or not all(0<d<=31 for d in days)):
        raise ValueError("Use 7–14 days of ordered observations and horizons up to 31 days.")
    hist,states=aligned(x,days)
    r=augment(hist)
    out=[]
    for d,(p,u) in zip(days,states):
        pred=position(dict(r,days=d,p=p,u=u),model)
        if pred is None:
            raise ValueError("Outside numerical domain")
        out.append(dict(days=d,position_km=pred))
    return dict(origin=x[-1,0],frame="GCRS",model=model,
                effective_CdA_over_mass_m2_kg=r["effective_cd_area_mass"],forecasts=out)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("history",type=Path)
    parser.add_argument("--days",nargs="+",type=float,default=[7.,30.])
    parser.add_argument("--model",choices=("all","solar-model"),default="solar-model")
    args=parser.parse_args()
    torch.set_num_threads(1)
    print(json.dumps(predict(read(args.history),args.days,args.model),allow_nan=False))
