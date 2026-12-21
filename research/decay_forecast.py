"""Forecast with the event-excluded low-altitude model from GCRS histories in SI units."""
import argparse,json
from research.decay_fit import forecast,read,Path,torch

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("history",type=Path)
    parser.add_argument("--days",nargs="+",type=float,default=[7.,30.])
    args=parser.parse_args()
    torch.set_num_threads(1)
    print(json.dumps(dict(frame="GCRS",days=args.days,position_km=forecast(read(args.history),args.days)),allow_nan=False))
