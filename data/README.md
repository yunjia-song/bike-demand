# Daily rental counts

[day.csv](day.csv) is a byte-for-byte extract of the daily table from the [UCI download](https://archive.ics.uci.edu/static/public/275/bike+sharing+dataset.zip). The hourly file is outside this analysis. The data describe Capital Bikeshare rentals in the Washington, DC area.

## Attribution

Hadi Fanaee-T (2013). [Bike Sharing](https://doi.org/10.24432/C5W894) [Dataset]. UCI Machine Learning Repository. [Dataset page and field documentation](https://archive.ics.uci.edu/dataset/275/bike+sharing+dataset). UCI lists the dataset under [Creative Commons Attribution 4.0 International](https://creativecommons.org/licenses/by/4.0/).

Hadi Fanaee-T and João Gama. *Event labeling combining ensemble detectors and background knowledge*. Published online in 2013. DOI `10.1007/s13748-013-0040-3`.

The CSV is unchanged, including its original CRLF line endings. This project adds date splits, lagged forecasts, errors and a chart. No endorsement by the data creator or operator is implied.

## Inputs and checks

| Field | Use |
| --- | --- |
| `dteday` | Verify that each calendar day from 2011-01-01 through 2012-12-31 appears exactly once, in order. |
| `cnt` | System-wide daily rental count. Only earlier counts enter a forecast. |
| `casual`, `registered` | Verify nonnegative counts and that their sum equals `cnt`. |

All 731 rows pass. The total is 3,292,679 rentals. The remaining columns are unused. No days are filled, dropped or adjusted. The sensitivity calculation changes the dates scored, keeping all history intact.

## Verify the source

The SHA-256 digest of `day.csv` is

```text
a6bcf826782d3c0fbfdcbeead17cd0884185a0dafe8ff10cd48a874ee7ba18be
```

The main script verifies it on every run. To compare with a new UCI download without overwriting the included file, save the ZIP separately and run the following from the project folder, substituting its actual path.

```sh
python3 -c 'import sys, zipfile, hashlib; print(hashlib.sha256(zipfile.ZipFile(sys.argv[1]).read("day.csv")).hexdigest())' /path/to/download.zip
```

If the digest changes, check the download, line endings and source version before comparing results.
