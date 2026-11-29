# Customer Segmentation for Marketing (RFM + K-Means)

> An AI-based system that analyses customer purchasing behaviour and groups customers by their spending and shopping habits, helping businesses understand their customers and improve marketing strategies.

**Course:** ARTI303 – Programming for Artificial Intelligence · **Track:** AI for Sales

> **TEAM STARTER — INCOMPLETE:** Student TODOs intentionally raise `NotImplementedError`. Complete them before running the end-to-end app. The retained results, figures and example outputs refer to the original completed reference version, not to this starter. See [TEAM_TASKS.md](TEAM_TASKS.md) for ownership and implementation guidance.

---

## 1. Problem definition

| | |
|---|---|
| **Target user** | Marketing teams and owners of retail / e-commerce businesses |
| **Problem** | Businesses often send the same campaign to every customer. That wastes budget on customers who have already left and under-serves the few customers who bring most of the revenue. With thousands of customers, nobody can group them by hand. |
| **Objectives** | (1) Clean and explore real transaction data. (2) Describe every customer with Recency, Frequency and Monetary (RFM) features. (3) Group customers automatically with K-Means. (4) Give each group a business name and a concrete marketing action. (5) Deliver all of this in an easy Streamlit app. |
| **Inputs** | A transaction file (CSV/XLSX) in Online Retail (II) format, the number of segments *k*, or the R/F/M values of one new customer |
| **Outputs** | Validation report, cleaning log, EDA charts and KPIs, k-evaluation metrics, segment profiles with names and recommendations, a segment for a new customer, and downloadable CSV/Markdown files |
| **Why AI?** | Nobody tells us the "right" customer groups in advance, so there are no labels. Unsupervised learning (clustering) finds natural groups in the data. Fixed hand-made thresholds cannot adapt to a new dataset, but K-Means can. |

### Comparison with existing solutions

| Solution | Strengths | Limitations | Our approach |
|---|---|---|---|
| Manual RFM scoring in spreadsheets (quintiles + rules) | Simple and transparent | Fixed, arbitrary cut-offs; manual work; does not adapt to the data | Implemented as the **baseline** and compared with K-Means (section 8) |
| CRM segmentation (HubSpot, Salesforce Marketing Cloud) | Integrated with campaigns | Paid; mostly rule-based lists you define yourself; vendor lock-in | Free, open, data-driven, explainable |
| Generic BI dashboards (Power BI, Tableau) | Strong visualisation | Show *what* happened but do not group customers automatically | Visualisation **plus** an ML grouping and recommended actions |

---

## 2. Dataset, licence and ethics

- **Source:** Chen, D. (2019). *Online Retail II* [Dataset]. UCI Machine Learning Repository. <https://archive.ics.uci.edu/dataset/502/online+retail+ii>
- **Licence:** CC BY 4.0 (sharing and adaptation are allowed with attribution)
- **Content:** 1,067,371 transaction lines from a UK online gift-ware retailer, 01/12/2009 – 09/12/2011, in two Excel sheets (`Year 2009-2010`, `Year 2010-2011`)
- **Ethics / privacy:** No personal data is used. `Customer ID` is an anonymous number, and no names, e-mails or addresses exist in the data. Results describe groups, not individuals.
- **Limitations:**
  - About 22% of the rows have no Customer ID and cannot be segmented.
  - Many customers are **wholesalers**, so the results are less typical of retail consumers.
  - There is a single retailer, mostly from the UK (83.7% of revenue), and the data is from 2009–2011.
  - There are no demographic or web-behaviour data, so the segments rely on purchases only.
- The raw file is **not committed** (see `.gitignore`). A small sample of 400 whole customers (51,442 rows, 4.7 MB) is committed in `data/sample/`.

---

## 3. Architecture

```mermaid
flowchart LR
    A[Load<br/>data_loader.py] --> B[Validate<br/>data_loader.py]
    B --> C[Clean<br/>cleaning.py]
    C --> D[Explore<br/>eda.py]
    D --> E[Visualize<br/>eda.py]
    C --> F[Transform: RFM, outlier cap,<br/>log1p, StandardScaler<br/>features.py]
    F --> G[Model: K-Means + evaluation,<br/>naming, baseline<br/>model.py]
    G --> H[Export: CSV, joblib, PNG<br/>pipeline.py]
    H --> I[Summary: summary.md<br/>pipeline.py]
    I --> J[Streamlit app<br/>app.py]
    K[(config.yaml)] -.-> A & C & F & G
```

`src/pipeline.py` only chains the modules. Both the CLI and `app.py` call `run_pipeline()`, so no logic is duplicated.

## 4. Project structure

```
customer-segmentation/
├── app.py                  # Streamlit interface
├── config.yaml             # paths, column mapping, cleaning rules, k range, seed (config example)
├── requirements.txt
├── README.md
├── src/
│   ├── __init__.py
│   ├── data_loader.py      # Load + Validate (+ sample creation)
│   ├── cleaning.py         # Clean (9 steps, cleaning log, outlier capping)
│   ├── eda.py              # Explore + Visualize (KPIs, charts)
│   ├── features.py         # RFM + Transform (log1p, StandardScaler)
│   ├── model.py            # K-Means, evaluation, naming, baseline, prediction
│   ├── pipeline.py         # End-to-end orchestration + Export + Summary (CLI)
│   └── utils.py            # config, logging, custom exceptions
├── data/
│   ├── raw/                # put online_retail_II.xlsx here (not committed)
│   └── sample/             # online_retail_sample.csv (committed)
├── tests/                  # pytest (synthetic fixtures + end-to-end)
├── reports/
│   ├── figures/            # PNG charts generated by the pipeline
│   └── report_outline.md
├── notebooks/01_exploration.ipynb
├── outputs/                # generated CSVs, model, summary (not committed)
└── logs/app.log            # log file (not committed)
```

## 5. Setup

Requires Python 3.10+ (developed and tested with Python 3.13).

```bash
python -m venv .venv
# Windows:            .venv\Scripts\activate
# macOS / Linux:      source .venv/bin/activate
pip install -r requirements.txt
```

**Full dataset (optional):** download `online_retail_II.xlsx` from the UCI page above and save it as `data/raw/online_retail_II.xlsx`. Everything else also works with the bundled sample alone.

## 6. How to run

| Task | Command |
|---|---|
| (Re)generate the sample from the raw file | `python -m src.data_loader --make-sample` |
| Run the pipeline on the sample | `python -m src.pipeline --data data/sample/online_retail_sample.csv --k 4` |
| Run the pipeline on the full dataset | `python -m src.pipeline --k 4` (uses the raw file if present, otherwise the sample) |
| Start the app | `streamlit run app.py` |
| Run the tests | `pytest -q` |

The first read of the Excel file takes about 2–3 minutes. The two sheets are then cached as `data/raw/online_retail_II_cache.csv`, so later runs take about 1 minute in total.

The pipeline writes these files to `outputs/`: `cleaned_transactions.csv`, `customer_segments.csv`, `cluster_profiles.csv`, `k_evaluation.csv`, `cleaning_log.csv`, `baseline_crosstab.csv`, `kmeans_model.joblib` and `summary.md`. The charts go to `reports/figures/`.

## 7. Example inputs and expected behaviour

| Input | Expected behaviour |
|---|---|
| Bundled sample, k = 4 | 51,442 rows → 47,462 after cleaning, 395 customers, 4 named segments |
| Upload of the full `online_retail_II.xlsx` | Both sheets are read and concatenated, and the same pipeline runs as in the CLI (expect about 1–3 minutes; tested via the CLI, not via upload) |
| File in the old v1 format (`InvoiceNo`, `UnitPrice`, `CustomerID`) | Columns are mapped automatically through `config.yaml` |
| CSV without a `Price` column | Friendly error: *"Missing required column(s): Price …"* |
| Empty CSV / header only | *"The dataset is empty - no rows to analyse."* |
| Corrupted `.xlsx` | *"… is not a valid Excel file …"* |
| Dates such as `"xx"` | *"100% of InvoiceDate values could not be read as dates."* |
| Data with fewer than 20 valid customers | *"Only N customer(s) found after cleaning; at least 20 are needed …"* |
| Predict: Recency 10, Frequency 20, Monetary 6,000 | Segment **Champions** plus the VIP / loyalty recommendation |
| Predict: Recency −5 | *"Invalid input: Recency … cannot be negative."* |

All errors appear as `st.error` messages in the app (never a traceback). Full details are written to `logs/app.log`.

## 8. Historical reference results (original full project, full dataset, k = 4, seed 42)

These numbers come from `python -m src.pipeline --k 4` on the full dataset (`outputs/summary.md`, `outputs/k_evaluation.csv`).

**Data cleaning:** 1,067,371 → 776,577 rows (72.8% kept). 5,852 customers, 36,594 invoices, 4,619 products, 41 countries, £17,068,567.97 revenue.

| Step | Rows removed |
|---|---|
| Exact duplicates | 34,335 |
| Missing Customer ID | 235,151 |
| Cancellations (`C…`) | 18,390 |
| Quantity/Price ≤ 0 | 70 |
| Non-product stock codes | 2,848 |

**Outliers:** values above Q3 + 3·IQR were capped (not removed). This affected 204 customers on Frequency (cap 25 orders) and 366 on Monetary (cap £7,945.40), and only changes the clustering input. The profiles below use the real, uncapped values.

**k evaluation**

| k | Inertia | Silhouette ↑ | Davies-Bouldin ↓ | Calinski-Harabasz ↑ |
|---|---|---|---|---|
| 2 | 8219.97 | **0.443** | **0.860** | **6644.4** |
| 3 | 6028.03 | 0.352 | 1.042 | 5592.8 |
| **4** | 4565.57 | 0.377 | 0.920 | 5546.5 |
| 5 | 3855.96 | 0.336 | 0.966 | 5193.7 |
| 6 | 3296.81 | 0.341 | 0.936 | 5057.0 |
| 7 | 2942.79 | 0.304 | 0.961 | 4837.6 |
| 8 | 2665.21 | 0.306 | 0.993 | 4664.5 |
| 9 | 2462.23 | 0.302 | 1.010 | 4477.4 |
| 10 | 2282.30 | 0.288 | 1.015 | 4344.1 |

**Why k = 4?** k = 2 scores best on the metrics, but it only separates "active" from "inactive" customers, which is too coarse to plan campaigns. Among k ≥ 3, k = 4 has the best silhouette (0.377) and Davies-Bouldin (0.920) scores, the elbow curve flattens after k = 4, and each of the four groups maps to a distinct marketing action.

**Robustness:** re-training with 5 other random seeds gives a mean Adjusted Rand Index of **0.997**, so the segments are stable.

**Segments (k = 4)**

| Segment | Customers | % customers | % revenue | Mean Recency (days) | Mean Frequency | Mean Monetary (£) | Action |
|---|---|---|---|---|---|---|---|
| Champions | 1,342 | 22.9% | **75.8%** | 30.8 | 17.9 | 9,636 | VIP / loyalty programme, referrals |
| At Risk | 1,444 | 24.7% | 15.5% | 244.0 | 4.7 | 1,837 | Personalised win-back discount |
| New / Promising | 1,202 | 20.5% | 5.5% | 30.7 | 2.8 | 774 | Onboarding series, second-order incentive |
| Hibernating / Lost | 1,864 | 31.9% | 3.2% | 399.2 | 1.3 | 298 | Low-cost re-activation only |

**Baseline comparison:** classic RFM quintile rules give 6 segments, with a silhouette of **0.224** in the same feature space versus **0.377** for K-Means. The agreement between the two is moderate (ARI 0.545). For example, the rules label 559 of K-Means' *At Risk* customers as "Loyal Customers". K-Means sees that these customers have not bought for about 8 months, because it uses the actual distances between customers instead of fixed quintile cut-offs. The crosstab is in `outputs/baseline_crosstab.csv`.

Key charts are in `reports/figures/`: `k_evaluation.png`, `clusters_pca.png`, `snake_plot.png`, `segment_sizes.png`, `rfm_distributions.png`, `monthly_revenue.png` and others.

On the **sample** (395 customers), k = 4 gives a silhouette of 0.380, a stability ARI of 1.000, and the same four segment types.

## 9. Testing

The tests in `tests/` use small synthetic DataFrames, so they run in about 20 seconds without the raw file. They cover the following:
- **Loader:** missing columns, an empty file, bad dates, v1/v2 column mapping, report counts, wrong or corrupt files, and whole-customer sampling.
- **Cleaning:** each rule is removed correctly, `TotalPrice` is correct, the cleaning log counts are right, and outlier capping works.
- **Features:** RFM values are checked exactly against a hand calculation, and scaled features have mean 0 and standard deviation 1.
- **Model:** the number of labels equals k, the metrics are in valid ranges, every cluster gets a unique name, prediction works and invalid input is rejected, and save/load works.
- **Pipeline:** a full run on the sample writes every output file, and the clear errors for bad input are raised.

Historical result reported for the original complete version: `pytest -q` → **45 passed**. The starter version is intentionally incomplete; rerun tests after the TODOs are implemented.

## 10. Limitations

- K-Means assumes roughly spherical clusters of similar size. Customer behaviour is a continuum, so the boundaries between segments are soft (silhouette ≈ 0.38 means moderate separation).
- Segment names come from simple rules on the cluster centroids. They are a starting point for business review, not ground truth.
- RFM ignores *what* customers buy, their margins and returns. Wholesalers and consumers are mixed together.
- There are no labels, so evaluation uses internal metrics only. Real validation would need A/B tests of the recommended campaigns.
- The snapshot date is the end of the dataset (2011-12-10). The results describe that moment, not today.

## 11. Assigned team responsibilities (planned, not completed contributions)

| Member | Student ID | Assigned responsibility |
|---|---|---|
| Fatima Alhajri (Student 1) | TBD | Data loading, validation, basic logging and integration; loader and pipeline tests |
| Baraa Derbaa (Student 2) | TBD | Transaction cleaning and cleaning tests |
| Fatimah Alharbi (Student 3) | TBD | EDA and visualization; review of retained Streamlit interface |
| Sarah Alshmrani (Student 4) | TBD | RFM, feature engineering, scaling and preprocessing; review AI-assisted outlier capping and model training; feature tests |
| Noura Alsultan (Student 5) | TBD | Results interpretation, segment profiles, recommendations, input validation, summary and export; model tests |

## 12. AI tool disclosure

The original project's README states that Claude Code (Anthropic) generated the initial code structure, modules, tests and documentation from a team prompt. This starter revision retains selected AI-assisted code and replaces selected implementation sections with student TODOs. The assignments above identify future responsibilities, not evidence of independent authorship. Record actual prompts, reviews, changes, test results and contributions as work progresses. Retained documentation and figures are historical reference material, not results of this unfinished starter.

## 13. References

- Chen, D. (2019). Online Retail II. UCI Machine Learning Repository. https://doi.org/10.24432/C5CG6D
- Chen, D., Sain, S. L., & Guo, K. (2012). Data mining for the online retail industry: A case study of RFM model-based customer segmentation using data mining. *Journal of Database Marketing & Customer Strategy Management*, 19(3), 197–208.
- Pedregosa, F. et al. (2011). Scikit-learn: Machine Learning in Python. *JMLR*, 12, 2825–2830.
