"""Forecast from a sorted JSON array of GCRS epochs (Unix seconds), metres and m/s."""
import argparse,json
from research.energy_fit import forecast,read,Path,torch


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("history",type=Path)
    parser.add_argument("--days",type=float,nargs="+",default=[7.,30.])
    parser.add_argument("--weights",type=Path,default=Path("examples/energy_v2.json"))
    args=parser.parse_args()
    torch.set_num_threads(1)
    print(json.dumps(dict(frame="GCRS",days=args.days,position_km=forecast(read(args.history),args.days,args.weights)),allow_nan=False))
