# Space-Track signup and one-command import

1. Submit the [Space-Track account form](https://www.space-track.org/auth/createAccount) with your own email and real registration details. Read the user agreement, verify your email and follow the approval instructions in the email. If approval is unclear, the form lists admin@space-track.org as the registration contact.
2. After approval, sign in in your browser and save one [SATCAT CSV snapshot](https://www.space-track.org/basicspacedata/query/class/satcat/format/csv) as `Z:\Major\data\raw\space-track\satcat.csv`. Use the complete snapshot, including decayed debris.
3. In [Space-Track's documentation](https://www.space-track.org/documentation), see the GP_HISTORY row under Usage. Its [yearly archive folder](https://ln5.sync.com/dl/afd354190/c5cd2q72-a5qjzp4q-nbjdiqkr-cenajuqu) is the bulk download route. Download **2007, 2008, 2009, 2010, 2021 and 2022** into the same folder. Keep the original names, such as `tle2007.txt.zip`. The importer also accepts `2007.zip` and the corresponding short names. Leave the archives zipped.
4. Run from the project folder in PowerShell:

```powershell
Set-Location Z:\Major
$env:PYTHONPATH = ".deps"
python -m debris.import_spacetrack
```

Use `--source "C:\path\to\exports"` if you downloaded to another folder. The command filters historical membership, extracts relevant TLE pairs, builds clean tracks, and runs the coverage audit. Completed yearly CSVs have SHA-256 receipts and are reused on restart. Review `data/raw/satcat-review.json` for rows where name and launch disagree, then inspect `data/clean/counts.json` and `data/clean/audit.json`. The four launch groups and event dates match the [NASA Orbital Debris Quarterly News event table](https://orbitaldebris.jsc.nasa.gov/quarterly-news/pdfs/ODQNv27i3.pdf). The auto-selected members require a real catalogue spot check.

The supplied six archives and catalogue were imported successfully. The pilot label windows fit inside them. The nominal Cosmos-1408 window extends into January 2023, so the full study should either add that segment or account for the archive boundary explicitly. See [the boundary audit](results/import-coverage-edge.json). Review the account agreement before sharing any downloaded data or analysis outside the authorised workspace.
