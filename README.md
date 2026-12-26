# Forecasting tomorrow’s bike rentals

This backtest compares four baselines for next-day bike rentals. Two use a single day's count, either from yesterday or from the same day last week. The other two use averages, one over the previous seven days and one over the last four matching weekdays.

**The seven-day average was most accurate in validation (January–June 2012).** Over the 184 test days from July through December, yesterday's count had the lowest mean absolute error at 840 rentals per day, compared with 872 for the seven-day average.

## A daily test with only past information

The [UCI Bike Sharing data](data/README.md) contain 731 daily Capital Bikeshare totals for 2011–2012. Each forecast assumes the previous day’s count is final. The target day’s observed weather would arrive too late. Its casual and registered rentals sum to the target, so the script uses them only to check the data.

The 2011 observations provide history. Each day, the script predicts the next total, records the actual count when available and adds it to the history. It selects the lowest **mean absolute error (MAE)** in January–June, then keeps that choice fixed for July–December. The table shows the average size of a miss in rentals per day. Lower is better.

| Forecast rule | Validation · 182 days | Test · 184 days |
| --- | ---: | ---: |
| Yesterday’s count | 900.6 | **840.1** |
| Same day last week | 1,090.8 | 1,129.8 |
| Mean of the last four matching weekdays | 916.0 | 964.7 |
| Mean of the previous seven days | **823.9** | 871.6 |

## The largest miss

<picture>
  <source media="(max-width: 680px)" srcset="results/forecast-mobile.svg">
  <img src="results/forecast.svg" alt="The seven-day average had its largest test error on October 29, 2012. It predicted 7,047 rentals. Only 22 were recorded.">
</picture>

On October 29 the average still included six days above 7,000 rentals. It predicted 7,047 against just 22 recorded. On October 30 it predicted 6,042 against 1,096. Yesterday’s count adjusted more quickly, then missed the October 31 rebound to 5,566. The data alone cannot explain the drop.

Leaving October 29 out of the scoring while keeping it in the forecast history gives MAEs of 837.9 for the seven-day average and 820.4 for yesterday. The ranking holds. The [monthly results](results/metrics.csv) show that the average beat yesterday in August, September and October. It lagged furthest behind in November.

## Implications for planning

Keep yesterday’s count as a benchmark. One historical half-year is limited evidence for future seasons. Recorded rentals depend on service availability, and **system totals cannot show which stations need more bikes**.

MAE gives equal weight to overestimates and underestimates. A planner might value them differently. Rescoring the same dates is exploratory. A new policy would need a fresh evaluation period.

## Reproduce offline

From this directory, using Python 3.9+ and its standard library, run

```sh
python3 -B forecast.py
python3 -B -m unittest -v
```

[forecast.py](forecast.py) checks the input and regenerates [daily forecasts](results/forecasts.csv), [MAE by period](results/metrics.csv) and the [desktop](results/forecast.svg) and [mobile](results/forecast-mobile.svg) charts. Scores use unrounded forecasts. Exports retain up to four decimal places. The [eight tests](test_forecast.py) cover dates, hand calculations, forecast timing, saved scores, chart labels and the plotted values at both widths.

H. Fanaee-T (2013), [Bike Sharing](https://doi.org/10.24432/C5W894), UCI Machine Learning Repository, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The daily file is unchanged. Forecasts, scores and chart are derived here. See the [source notes and paper credit](data/README.md).
