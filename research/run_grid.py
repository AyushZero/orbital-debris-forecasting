"""Run one pilot-grid stage with per-model checkpoints and a persistent job queue."""
import argparse
import json
from pathlib import Path
import subprocess
import sys

from debris.prepare import CLEAN, atomic
from debris.run import FOLDS, fingerprint


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tag",required=True)
    parser.add_argument("--limit",type=int,required=True,help="objects per cloud")
    parser.add_argument("--folds",choices=FOLDS,nargs="+",default=list(FOLDS))
    parser.add_argument("--seeds",type=int,nargs="+",default=[0])
    parser.add_argument("--models",nargs="+",choices=["fixed","density","encoder","joint"],
                        default=["fixed"])
    parser.add_argument("--weather",nargs="+",choices=["persistence","observed"],
                        default=["persistence","observed"])
    parser.add_argument("--fast",action="store_true")
    parser.add_argument("--stage",help="Optional distinct queue suffix for bounded batches")
    parser.add_argument("--plan-only",action="store_true",help="Save pending jobs without launching training")
    args = parser.parse_args()
    suffix = vars(args).pop("stage")
    plan_only = vars(args).pop("plan_only")
    if suffix is not None and (not suffix or not all(c.isalnum() or c in "_-" for c in suffix)):
        parser.error("Use letters, digits, hyphens or underscores in the stage name")
    if args.limit<=0 or any(seed<0 for seed in args.seeds):
        raise ValueError("Supply a positive bounded cloud limit and nonnegative seeds")
    output = Path("results")/args.tag
    output.mkdir(exist_ok=True,parents=True)
    stage = output/("queue-"+"-".join(args.models)+("-"+suffix if suffix else "")+".json")
    code = Path(__file__).resolve().parent.parent/"debris"
    config = dict(vars(args),code=fingerprint(sorted(code.glob("*.py"))),
                  clean_index_weather=fingerprint([CLEAN/"index.json",CLEAN/"weather.json"]))
    if stage.exists():
        state = json.loads(stage.read_text())
        if state["config"]!=config:
            raise ValueError(f"{stage} belongs to another stage configuration")
    else:
        state = dict(config=config,jobs={})
    for fold in args.folds:
        for seed in args.seeds:
            for model in args.models:
                key=f"{fold}/seed{seed}/{model}"
                cmd=[sys.executable,"-u","-m","debris.run","--tag",args.tag,"--fold",fold,
                     "--seed",str(seed),"--limit",str(args.limit),"--model",model,
                     "--weather",*args.weather]
                if args.fast:
                    cmd.append("--fast")
                complete=output/key/"complete.json"
                if plan_only:
                    state["jobs"].setdefault(key,dict(command=cmd,status="pending"))
                    continue
                if state["jobs"].get(key,{}).get("status")=="complete" and complete.is_file():
                    continue
                state["jobs"][key]=dict(command=cmd,status="running")
                atomic(stage,state)
                run=subprocess.run(cmd,check=False)
                if run.returncode or not complete.is_file():
                    state["jobs"][key].update(status="failed",returncode=run.returncode)
                    atomic(stage,state)
                    raise SystemExit(run.returncode or 1)
                state["jobs"][key]["status"]="complete"
                atomic(stage,state)
    if plan_only:
        atomic(stage,state)
        print(f"Queue saved without execution. See {stage}.")
    else:
        print(f"All jobs complete. See {stage}.")


if __name__ == "__main__":
    main()
