# Downloaded input provenance

Retrieved 2026-12-13. The team supplied historical Space-Track archives and SATCAT separately in space-track/.

| Local file | Source and version | Checksum |
|---|---|---|
| gfz.txt | [GFZ daily Kp, ap, Ap, sunspot and flux snapshot](https://kp.gfz.de/fileadmin/files_for_gfz_cms/Kp_ap_Ap_SN_F107_since_1932.txt), file ends on 2026-12-12 including preliminary rows | SHA-256 5EF58822031EDD6258308DC5D220B793B3C4E6499866CB3064A57DA904382AFD |
| esa.zip | [ESA Collision Avoidance Challenge dataset, Zenodo record 4463683](https://zenodo.org/records/4463683), 2021 release | MD5 D19DC8875229F2F6893253C38ADDDC87 and SHA-256 DF1500146705305006EA506EECCC97F5C2E9593928D6650C503C4F5B5529D0BB |
| esa_train.csv | Competition train_data.csv from nested train_data.zip in ESA release | SHA-256 BA47CE80580D5D6FF523DDC1D724901DBDFB3A5AFDC5E755F0CA2BCEFE6E4EB6 |

GFZ provides licence and citation details in the file header. Cite [Matzka et al.](https://doi.org/10.1029/2020SW002641) and [the GFZ data record](https://doi.org/10.5880/Kp.0001). The parser skips preliminary days. It carries forward only the missing solar-flux field on definitive days at most two days after an observation and preserves the reported geomagnetic fields. The raw file retains the original sentinel values. Study-window fills are listed in results/gfz-audit.json.

Space-Track SATCAT and yearly TLE archives for 2007, 2008, 2009, 2010, 2021 and 2022 were supplied by the project owner in data/raw/space-track. The import receipts annual-YYYY.json record source and filtered CSV SHA-256 checksums. Original archive filenames were preserved.

On 2026-12-13 we checked the [Zenodo record 19439308](https://doi.org/10.5281/zenodo.19439308) API. zenodo-density-files.json holds file metadata only. Its 4,251,933,521-byte HDF5 product is an assimilated reduced-order state. Establish its observation overlap, scale and reconstruction procedure before treating it as external validation. The TU Delft archive lookup timed out. No new external observations entered the fits.

The team supplied tle2023.txt.zip for the extended CZ-6A study on 2026-12-13. SHA-256 8a2ebe56027e4d8a20ec3e4868e34ecca342c60e3c67b13f40bb4917cb082ca2. The receipt in results/transfer-2022/inputs.json covers the 2022 and 2023 archives and the SATCAT snapshot. The March 2021 events use the 2021 and 2022 archives identified in results/transfer-2021/inputs.json. Both extractions are separate from the original training index.

## RESURS O1 late-tracking subset

Reused the local SATCAT and annual 2021 and 2022 TLE archives. The [snapshot](../../results/resurs-late-426d/prepared.json) records input digests and counts. The [builder](../../research/area2_holdout.py) selects DEBRIS, launch 1994-074 and exact name RESURS O1 DEB. The start on 1 January 2021 is an archive boundary. Earlier records visible in those extracts trigger exclusion. Absence of earlier records cannot establish a fragment creation date. No new external track downloads were needed.

## H06 historical transfer

Reused space-track/satcat.csv, tle2022.txt.zip and tle2023.txt.zip. [Group selection](../../CONFIRM_PROTOCOL.md) lists launch IDs and event sources. [Inventory code](../../research/confirm_inventory.py) seals SHA-256 input hashes and extracts the 426-day interval starting 1 October 2022. No new TLE downloads. Eligibility is based on TLE epoch, without verified publication latency. The local archive and derived histories remain subject to the applicable data terms.

## Four additional Space-Track archives

Used the 2018, 2019, 2024 and 2025 annual TLE ZIPs supplied locally. Per-year source or legacy manifests in results/calendar-v1 record archive SHA-256 digests. Extraction verifies ZIP integrity, handles the nested 2025 member and preserves the older 68-character line format. [Calendar audit](../../CALENDAR_RESULTS.md) reports missing checksums and [replay counts](../../results/calendar-v1/verification.csv). Data remain local.
