# Credit Markets and S&P 500 Volatility

**Nikola Samardzic — Advanced Data Analytics — HEC Lausanne, 2026**

[Watch the project presentation on YouTube (15:01)](https://www.youtube.com/watch?v=kgLp521Vs-M)

## 1. Research Question

**Does credit-market information improve one-month-ahead forecasts of S&P 500 realised volatility beyond past volatility and the VIX?**

## 2. Project Overview

This project investigates whether information from the US corporate bond market provides additional predictive value for equity-market volatility.

Credit-market conditions reflect investors' risk appetite, financing conditions and compensation for bearing credit risk. These factors may contain information about future equity-market uncertainty beyond what is already reflected in historical volatility and option prices.

The analysis focuses on the Federal Reserve's Excess Bond Premium (EBP) and evaluates its contribution to forecasting the following month's realised volatility of the S&P 500.

The project also investigates whether the predictive value of credit-market information varies across market conditions, particularly during periods of financial stress.

## 3. Data

The study covers January 1990 to December 2025 and combines three financial datasets.

| Source | Dataset | Frequency | Role |
|---|---|---|---|
| Yahoo Finance | S&P 500 index (`^GSPC`) | Daily | Construction of realised volatility |
| Cboe | VIX Index | Daily | Implied volatility indicator |
| Federal Reserve Board | Excess Bond Premium (EBP) | Monthly | Credit-market indicator |

### Data sources

- [Yahoo Finance — S&P 500 Historical Data](https://finance.yahoo.com/quote/%5EGSPC/history/)
- [Cboe — VIX Historical Data](https://www.cboe.com/tradable-products/vix/vix-historical-data/)
- [Federal Reserve Board — Excess Bond Premium](https://www.federalreserve.gov/econres/notes/feds-notes/updating-the-recession-risk-and-the-excess-bond-premium-20161006.html)

### Data preparation

Daily S&P 500 returns are calculated from consecutive closing levels:

`daily_return = close_today / close_previous_trading_day - 1`

December 1989 observations are also collected to calculate the first daily return of January 1990.

Monthly realised volatility is calculated as the sample standard deviation of daily returns within each calendar month, annualised and expressed as a percentage:

`realised_volatility = standard_deviation(daily_returns) × sqrt(252) × 100`

The preparation script rounds annualised volatility to six decimal places before creating the next-month target. This limits differences in the last decimal places across computing environments.

The VIX is represented by its closing value on the final trading day of each month.

The EBP is lagged by one calendar month to account for its publication delay.

The preparation process includes checks for missing values, duplicate dates and chronological alignment across datasets.

The final dataset contains **431 monthly forecasting observations**.

### Data availability and usage

The repository includes the Federal Reserve Board's Excess Bond Premium (EBP) series used in this study. The snapshot in `data/snapshots/ebp.csv` contains 646 monthly observations from January 1973 to October 2026. Using this copy keeps the credit data consistent across runs even if the Federal Reserve revises its historical estimates.

The download script retrieves the S&P 500 and VIX series from their original providers and copies the EBP snapshot to `data/raw/ebp.csv`.

Access, automated collection and redistribution are subject to the respective providers' terms.

- [Yahoo Terms of Service](https://legal.yahoo.com/ie/fr/yahoo/terms/otos/index.html) — Automated data collection requires prior express permission.
- [Cboe Terms and Conditions](https://www.cboe.com/terms) — Historical market data are subject to proprietary rights and restrictions on reuse and redistribution.
- [Federal Reserve Board Disclaimer](https://www.federalreserve.gov/disclaimer.htm) — Board-produced information is generally in the public domain unless otherwise indicated.

Users should ensure that they have the necessary permissions before downloading or reusing the data.

## 4. Methodology

### Prediction target

The prediction target is the annualised realised volatility of the S&P 500 during the following calendar month.

Forecasts are formed at the end of each month using information associated with the current and preceding months.

### Predictor sets

Three predictor sets are compared to isolate the incremental contribution of each source of information.

| Specification | Predictors |
|---|---|
| A | Current realised volatility |
| B | Current realised volatility and VIX |
| C | Current realised volatility, VIX and lagged EBP |

The central comparison is between specifications B and C, which differ only through the inclusion of the EBP.

### Models

The main forecasting analysis uses three approaches.

- **Persistence benchmark:** forecasts next month's volatility using the current month's realised volatility.
- **Linear regression:** provides an interpretable baseline for assessing linear predictive relationships.
- **Feedforward neural network:** investigates potential nonlinear relationships between financial indicators and future volatility.

An additional **Gaussian Process Regression** model is evaluated during the validation period to investigate whether an alternative nonlinear modelling approach produces similar conclusions.

### Neural network configuration

The baseline neural network uses the following configuration.

| Parameter | Value |
|---|---|
| Hidden layers | 1 |
| Hidden neurons | 8 |
| Activation function | ReLU |
| Optimisation algorithm | L-BFGS |
| L2 regularisation (alpha) | 1.0 |
| Maximum iterations | 2,000 |
| Random seed | 42 |

Input variables are standardised using parameters estimated exclusively from the corresponding training observations.

## 5. Evaluation Strategy

The evaluation follows chronological order to preserve the temporal structure of financial data.

| Period | Target months | Observations |
|---|---|---:|
| Training | February 1990 – December 2014 | 299 |
| Validation | January 2015 – December 2019 | 60 |
| Test | January 2020 – December 2025 | 72 |
| **Total** | | **431** |

For the final test, the main models are refitted using the combined training and validation periods, resulting in 359 training observations.

All competing specifications are evaluated using identical forecast months.

Forecast accuracy is measured using:

- **Mean Absolute Error (MAE)** — the average absolute forecasting error.
- **Root Mean Squared Error (RMSE)** — a measure that assigns greater weight to large forecasting errors.

Both metrics are expressed in annualised volatility percentage points. Lower values indicate greater forecasting accuracy.

## 6. Robustness and Additional Analyses

### Expanding-window validation

Models are retrained before each validation year from 2015 to 2019 using all preceding observations.

This analysis examines whether the contribution of the EBP remains consistent across different training periods.

### Neural network sensitivity

Five neural network configurations are evaluated using ten random initialisations each.

The analysis considers:

- Hidden layer sizes of 4, 8 and 16 neurons.
- Regularisation parameters of 0.1, 1.0 and 10.0.
- Random seeds from 42 to 51.

Each configuration is evaluated with and without the EBP, resulting in 100 neural network fits.

Training and validation errors are compared to investigate potential overfitting.

### Gaussian Process Regression

Gaussian Process Regression is evaluated using a Radial Basis Function (RBF) kernel combined with a White Kernel to account for observation noise.

This supplementary analysis examines whether the predictive contribution of the EBP persists under an alternative nonlinear specification.

### Monthly forecast error analysis

Individual monthly forecasting errors are examined to identify observations that contribute disproportionately to differences in aggregate performance.

### Financial stress analysis

An exploratory analysis investigates whether the predictive contribution of the EBP varies during periods of elevated financial stress.

Market conditions are classified using the highest daily VIX closing value during the month preceding the forecast target.

Two thresholds are considered:

- **Financial stress:** VIX above 35.
- **Extreme financial stress:** VIX above 40.

The analysis also examines the sensitivity of the results to the exclusion of April 2020 and May 2025, the two months with the largest positive contributions to the neural network's squared error improvement.

### EBP publication lag

Could the one-month publication lag explain the small gains? An exploratory check replaces the lagged EBP in C with the forecast month’s EBP (C0). For a forecast made on 30 April for May, C uses March’s EBP and C0 uses April’s. A manager could estimate April’s EBP at month-end, but the accuracy of that estimate is unknown. C0 uses the subsequently published, revised value from the same historical snapshot. Its scores describe a hypothetical scenario. The main comparison remains B versus C.

The check refits all three specifications on the original time splits, with neural network seeds 42–51. It reports the original configuration and counts how often C0 reduces each error relative to B and C separately. The same months are used in every run.

These supplementary analyses are interpreted as exploratory robustness checks because they were developed after observing the initial test results.

## 7. Main Results

### Out-of-sample forecasting performance

These results cover January 2020 to December 2025. The neural network uses seed 42 in the main comparison. All scores below come from GitHub Codespaces.

| Model | MAE | RMSE |
|---|---:|---:|
| Persistence | 6.73 | 12.70 |
| Linear regression A | 5.99 | 11.33 |
| Neural network A | 6.12 | 11.82 |
| Linear regression B | 5.27 | **9.84** |
| Neural network B | 6.37 | 13.68 |
| Linear regression C | **5.22** | 9.86 |
| Neural network C | 5.99 | 11.16 |

### Key findings

- Including the VIX substantially improves linear regression forecasts relative to using past realised volatility alone.
- Adding the EBP provides a marginal improvement in linear regression MAE, accompanied by a slight deterioration in RMSE.
- The EBP reduces the network's absolute error in 33 of 72 test months. Excluding April 2020 and May 2025, it increases MAE by about 0.38 percentage points.
- During validation, the EBP increases the MAE of all three machine learning approaches.
- The EBP reduces validation MAE in 6 of 50 paired network fits. All five configurations have negative median gains in both MAE and RMSE.

### Financial stress results

The table below reports the relative reduction in MAE obtained by adding the EBP. Positive values indicate improved forecasting accuracy.

| Market conditions | Months | Linear regression | Neural network |
|---|---:|---:|---:|
| Normal (VIX ≤ 35) | 61 | −1.46% | −6.34% |
| Stress (VIX > 35) | 11 | +4.11% | +17.25% |
| Stress excluding two exceptional months | 9 | +0.99% | −9.97% |
| Normal (VIX ≤ 40) | 66 | −0.75% | −6.63% |
| Extreme stress (VIX > 40) | 6 | +4.01% | +21.45% |
| Extreme stress excluding two exceptional months | 4 | −0.11% | −10.48% |

![EBP forecast gains across market conditions](figures/stress_gains.png)

### Timing of the EBP release

The hypothetical C0 model uses the EBP for the month in which the forecast is made. The following counts show how often C0 lowered the neural network's error across ten initialisations.

| Period | Compared with | Lower MAE | Lower RMSE |
|---|---|---:|---:|
| Validation | B (no EBP) | 1/10 | 7/10 |
| Validation | C (lagged EBP) | 6/10 | 8/10 |
| Test | B (no EBP) | 6/10 | 7/10 |
| Test | C (lagged EBP) | 6/10 | 6/10 |

The apparent advantage of earlier access to the EBP depends on the evaluation period and the error measure.

### Conclusion

The Excess Bond Premium provides limited and unstable incremental predictive value for one-month-ahead S&P 500 realised volatility forecasts beyond past volatility and the VIX.

Its contribution appears stronger during certain episodes of financial stress. However, these improvements are sensitive to a small number of exceptional observations, particularly for the neural network.

## 8. Repository Structure

```text
ada-credit-volatility/
├── data/
│   └── snapshots/
│       └── ebp.csv
├── docs/
│   └── proposal.md
├── figures/
│   ├── ebp.png
│   ├── monthly_credit_gains.png
│   ├── sp500_realised_volatility.png
│   ├── stress_gains.png
│   └── vix.png
├── scripts/
│   ├── download_data.py
│   ├── explore_data.py
│   ├── build_monthly_dataset.py
│   ├── plot_data.py
│   ├── forecast_models.py
│   ├── evaluate_linear_models.py
│   ├── evaluate_neural_networks.py
│   ├── validate_by_year.py
│   ├── network_sensitivity.py
│   ├── evaluate_gaussian_process.py
│   ├── evaluate_test_models.py
│   ├── analyse_test_errors.py
│   ├── plot_credit_gains.py
│   ├── analyse_stress.py
│   ├── plot_stress_gains.py
│   └── check_ebp_timing.py
├── .gitignore
├── README.md
├── requirements.txt
└── run_all.py
```

The scripts create `data/raw/`, `data/processed/` and `results/` automatically.

The `forecast_models.py` module contains shared model definitions and predictor sets imported by the evaluation scripts.

## 9. Installation and Reproducibility

### Requirements

The project was developed and tested with Python 3.14.2 in GitHub Codespaces.

The `requirements.txt` file specifies the exact versions of the required Python packages to improve reproducibility across computing environments.

The analysis through Step 6 takes approximately **30 seconds** in the tested GitHub Codespaces environment, excluding dependency installation and data downloads.

No GPU or specialised computing hardware is required.

### Step 1 — Clone the repository

```bash
git clone https://github.com/niko1012/ada-credit-volatility.git
cd ada-credit-volatility
```

### Step 2 — Install dependencies

```bash
python -m pip install -r requirements.txt
```

### Choose how to run the analysis

After Steps 1 and 2, choose one of the following options from the repository root. The data providers' access conditions in Section 3 apply to both.

**Option A — Run the full analysis**

```bash
python run_all.py
```

This command runs all 15 scripts in Steps 3–7 in order. It downloads the S&P 500 and VIX data, uses the saved EBP snapshot, and regenerates the monthly dataset, results and figures. It overwrites existing outputs and stops if a script fails. Once it finishes, you can skip to [Generated outputs](#generated-outputs).

**Option B — Run individual scripts**

Follow Steps 3–7 below. If you already have the raw files in `data/raw/` and want to keep them, skip `download_data.py` and start with `explore_data.py`.

### Step 3 — Obtain and prepare the data

```bash
python scripts/download_data.py
python scripts/explore_data.py
python scripts/build_monthly_dataset.py
python scripts/plot_data.py
```

These scripts obtain the datasets, perform initial quality checks, construct the monthly forecasting dataset and generate descriptive figures.

### Step 4 — Validate the models

```bash
python scripts/evaluate_linear_models.py
python scripts/evaluate_neural_networks.py
python scripts/validate_by_year.py
python scripts/network_sensitivity.py
python scripts/evaluate_gaussian_process.py
```

### Step 5 — Reproduce the final forecasting results

```bash
python scripts/evaluate_test_models.py
python scripts/analyse_test_errors.py
python scripts/plot_credit_gains.py
```

### Step 6 — Analyse financial stress periods

```bash
python scripts/analyse_stress.py
python scripts/plot_stress_gains.py
```

### Step 7 — Check the impact of the EBP publication lag

```bash
python scripts/check_ebp_timing.py
```

### Generated outputs

The following files are generated automatically during execution.

| File | Description |
|---|---|
| `data/processed/monthly_dataset.csv` | Monthly forecasting dataset |
| `results/yearly_validation.csv` | Expanding-window validation results |
| `results/network_sensitivity.csv` | Neural network sensitivity results |
| `results/gaussian_process_validation.csv` | Gaussian process validation results |
| `results/test_scores.csv` | Final forecasting performance |
| `results/test_predictions.csv` | Individual monthly forecasts |
| `results/stress_analysis.csv` | Performance across market conditions |
| `results/ebp_timing.csv` | Exploratory comparison of B, C and C0 across periods and seeds |
| `figures/` | Descriptive and forecasting figures |

A rerun on macOS (Apple Silicon) with the same package versions produced a byte-for-byte identical monthly CSV. The linear test scores matched to two decimals. For neural network C, test MAE and RMSE were 6.01 and 11.19 on macOS compared with 5.99 and 11.16 in Codespaces. C0 beat B on validation MAE in 2 of 10 initialisations on macOS and 1 of 10 in Codespaces. The six-decimal rounding step was introduced after comparing the two environments. It standardised the inputs in this check, although neural network fits still varied.

Future downloads of the S&P 500 or VIX series may also reflect provider revisions.

## 10. Limitations

Several limitations should be considered when interpreting the findings.

- The monthly forecasting dataset contains a relatively small number of observations, particularly for neural network estimation.
- The EBP is published with a delay and its historical estimates may be revised. The one-month lag approximates its publication timing, while the historical dataset does not reconstruct every original data release.
- The VIX measures implied volatility over approximately 30 days, whereas the forecasting target covers the following calendar month.
- Relationships between credit markets and equity volatility may change over time.
- The financial stress subsamples contain relatively few observations, limiting the generalisability of the findings.
- The analysis evaluates predictive relationships and does not establish causality.
