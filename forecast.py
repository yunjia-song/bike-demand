"""One-day-ahead backtest for Capital Bikeshare daily rental counts."""

import csv
import hashlib
from datetime import date, timedelta
from pathlib import Path
from statistics import mean

from draw import draw_chart

HERE = Path(__file__).resolve().parent
DATA = HERE / "data" / "day.csv"
SHA256 = "a6bcf826782d3c0fbfdcbeead17cd0884185a0dafe8ff10cd48a874ee7ba18be"
FIRST = date(2011, 1, 1)
VALIDATION = date(2012, 1, 1)
TEST = date(2012, 7, 1)
END = date(2013, 1, 1)  # Exclusive
MODELS = ("yesterday", "week_ago", "same_weekday_4", "mean_7")


def load_counts():
    """Reject changes to the snapshot and dates that would break calendar lags."""
    if hashlib.sha256(DATA.read_bytes()).hexdigest() != SHA256:
        raise ValueError("Unexpected day.csv. Check the original bytes in data/README.md.")
    counts = {}
    with DATA.open(encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            day = date.fromisoformat(row["dteday"])
            if day != FIRST + timedelta(days=len(counts)):
                raise ValueError(f"Missing, duplicate or out-of-order day at {day}")
            total = int(row["cnt"])
            casual, registered = int(row["casual"]), int(row["registered"])
            if min(casual, registered) < 0 or total != casual + registered:
                raise ValueError(f"Inconsistent rental counts at {day}")
            counts[day] = total
    if len(counts) != (END - FIRST).days:
        raise ValueError("Incomplete coverage for 2011 and 2012")
    return counts


def predict(history):
    """The last item is yesterday. No target-day information is passed in."""
    if len(history) < 28:
        raise ValueError("The four-week rule needs at least 28 days")
    return {
        "yesterday": history[-1],
        "week_ago": history[-7],
        "same_weekday_4": mean(history[-k] for k in (7, 14, 21, 28)),
        "mean_7": mean(history[-7:]),
    }


def backtest(counts, start, stop):
    history = [count for day, count in counts.items() if day < start]
    rows = []
    day = start
    while day < stop:
        estimates = predict(history)
        actual = counts[day]
        rows.append({"date": day, "actual": actual, **estimates})
        history.append(actual)  # Available tomorrow, never for today's estimate.
        day += timedelta(days=1)
    return rows


def absolute_error(row, model):
    return abs(row[model] - row["actual"])


def score(rows):
    return {model: mean(absolute_error(r, model) for r in rows) for model in MODELS}


def write_csv(path, rows):
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys(), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def run(out):
    counts = load_counts()
    validation = backtest(counts, VALIDATION, TEST)
    validation_mae = score(validation)
    selected = min(MODELS, key=validation_mae.get)
    print(f"{len(counts)} days checked. Validation selects {selected}.")

    # Keep the selection fixed when scoring the second half of 2012.
    test = backtest(counts, TEST, END)
    worst = max(test, key=lambda r: absolute_error(r, selected))
    print(f"Largest miss for {selected}: {worst['date']}, "
          f"forecast {worst[selected]:,.1f}, actual {worst['actual']:,}")

    periods = {"validation": validation, "test": test}
    for month in range(7, 13):
        periods[f"2012-{month:02}"] = [r for r in test if r["date"].month == month]
    # Rescore existing forecasts for all models. Never delete a date from history.
    periods[f"test_excl_{worst['date']}"] = [r for r in test if r != worst]
    metrics = []
    for period, rows in periods.items():
        scores = {f"{model}_mae": round(value, 4) for model, value in score(rows).items()}
        metrics.append({"period": period, "days": len(rows), **scores})
        print(period, len(rows), scores)

    forecasts = []
    for period in ("validation", "test"):
        for row in periods[period]:
            estimates = {m: round(row[m], 4) for m in MODELS}
            forecasts.append({"date": row["date"], "period": period,
                              "actual": row["actual"], **estimates})
    out.mkdir(exist_ok=True)
    write_csv(out / "forecasts.csv", forecasts)
    write_csv(out / "metrics.csv", metrics)
    draw_chart(out / "forecast.svg", test, selected, worst)


if __name__ == "__main__":
    run(HERE / "results")
