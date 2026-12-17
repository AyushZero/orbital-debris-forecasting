from research.h25_features import ROOT,OLD,H23,Path,verify,seal,digest,log


def main():
    verify(ROOT/"audit.json")
    paths=[Path(__file__),ROOT/"audit.json",Path("H25_PROTOCOL.md"),OLD/"complete.json",
           H23/"split.json",*[Path("research/"+k+".py") for k in
           ("h25_features","h25_audit","h24_model","h24_stats","h23_report","h23_model")]]
    seal(ROOT/"inputs.json",{p.as_posix():digest(p) for p in paths})
    log("H25c.1 Protocol, splits and prefix feature code frozen. Prepare 2024, 2022, 2025, 2023 in order.")


if __name__=="__main__":
    main()
