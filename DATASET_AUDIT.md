# MatchIQ — Raw Dataset Audit (`DATASET_AUDIT.md`)

**Dataset:** WDC Products Benchmark (`50pair` configuration)  
**Source:** Web Data Commons, University of Mannheim (`50pair.zip` & `val_pair.zip`)  
**Audit Script:** [audit_wdc.py](file:///c:/Users/ACER/OneDrive/Desktop/data%20science/mini%20project/scripts/audit_wdc.py)  
**Raw Summary Output:** [audit_summary.txt](file:///c:/Users/ACER/OneDrive/Desktop/data%20science/mini%20project/reports/audit_summary.txt)  
**Raw Archive Preservation:** Original `50pair.zip` and `val_pair.zip` in `data/raw/` remain unmodified; all inspection reads directly from compressed archives.

---

## Executive Verdict

**Dataset Suitability: PASS (with explicit domain & preprocessing adjustments).**  
There is **no fundamental blocker** requiring a dataset switch. However, the audit uncovered **four critical data realities** that directly shape our preprocessing, feature fusion, and evaluation design:

1. **Multi-lingual product titles** (English, Italian, Spanish, Romanian, Portuguese, etc.) — English-only stopword/stemming assumptions will hurt; character n-grams and alphanumeric model-token matching are essential.
2. **High `brand` missingness (63.4% at product level; only 14.57% of pairs have both brands)** — brand features must explicitly encode missingness (`match / mismatch / missing`) rather than dropping rows.
3. **Multi-currency prices** — 87.01% of pairs have both prices, but **only 14.94% of matching pairs share the same currency** (`EUR`, `USD`, `GBP`, `AUD`, `RON`, `HUF`, `MXN`, etc.), and price strings include scientific notation (`2.3E1`) and European comma formatting (`598,00 лв`).
4. **Cluster overlap across `rnd000un` splits** — `valid_large` and `rnd000un_gs` have **0% product ID overlap** with `train_large`, **but 100% cluster overlap** (`500/500`). Only `rnd100un_gs` has **0% ID, 0% cluster, and 0% pair overlap**.

---

## 1. Split Inventory & Label Balance

| Split File | Rows | Positives (`label=1`) | Negatives (`label=0`) | Hard Negatives |
|---|---:|---:|---:|---:|
| `train_small` | 2,500 | 500 (20.00%) | 2,000 (80.00%) | 1,000 |
| `train_medium` | 6,000 | 1,500 (25.00%) | 4,500 (75.00%) | 3,000 |
| `train_large` | **19,607** | **8,339 (42.53%)** | **11,268 (57.47%)** | **8,451** |
| `valid_small` | 2,500 | 500 (20.00%) | 2,000 (80.00%) | 1,000 |
| `valid_medium` | 3,500 | 500 (14.29%) | 3,000 (85.71%) | 2,000 |
| `valid_large` | **4,500** | **500 (11.11%)** | **4,000 (88.89%)** | **3,000** |
| `rnd000un_gs` | 4,500 | 500 (11.11%) | 4,000 (88.89%) | 3,000 |
| `rnd050un_gs` | 4,500 | 500 (11.11%) | 4,000 (88.89%) | 3,000 |
| `rnd100un_gs` | **4,500** | **500 (11.11%)** | **4,000 (88.89%)** | **3,000** |

*Note:* `train_large` has a 42.53% positive rate, whereas `valid_large` and all three gold-standard test sets have an **11.11% positive rate** (1:8 pos:neg). Threshold tuning and precision-recall evaluation on `valid_large` are therefore essential.

---

## 2. Product Category Distribution & Dominant Domains

`50pair` does **not** include an explicit `category` column. Keyword-based profiling across the **2,817 unique products** in `train_large` shows:

| Inferred Product Domain | Unique Products | Share |
|---|---:|---:|
| Electronics, PC & Networking | 1,589 | 56.41% |
| Other / Uncategorized *(watches, ink, studio gear, misc.)* | 785 | 27.87% |
| Mobile, Audio & Cameras | 251 | 8.91% |
| Home, Kitchen & Appliances | 90 | 3.19% |
| Fashion, Footwear & Accessories | 80 | 2.84% |
| Tools, Hardware & Industrial | 17 | 0.60% |
| Toys, Games & Media | 4 | 0.14% |
| Beauty, Health & Grocery | 1 | 0.04% |

**Dominant Domain:** **~65.3%** of the corpus is **Electronics, PC/Networking, Mobile, Audio, and Cameras**.

---

## 3. Representative Raw Matching & Non-Matching Pairs

### Matches (`label = 1`)
* **With Brand & Price (`pair_id=56034511#24655875`):**
  * Left: `TP-Link AC600 T2U Wireless USB Nano Adapter` | brand=`TP-Link` | `12.95 EUR`
  * Right: `TP-Link Archer T2U Nano AC600 WLAN USB Stick (433 MBit/s)` | brand=`TP-Link` | `13.93 EUR`
* **Multi-lingual & Missing Brand (`pair_id=18363535#60088869`):**
  * Left: `Scheda di rete wireless n 300mbps usb tp-link tl-wn821n` | brand=`None` | `9.26 EUR`
  * Right: `ADAPTADOR INALAMBRICO TP-LINK/USB 2.0/N300/QSS/TL-WN821N` | brand=`None` | `175.5 MXN`

### Hard Negatives (`label = 0, is_hard_negative = True`)
* **Different Model Numbers (`pair_id=83507493#35669685`):**
  * Left: `TP-LINK TL-WN781ND 150Mbps Wireless N PCI Express Adapter` | `4599 HUF`
  * Right: `TP-Link TL-WN725N Wireless N Nano USB Adapter 150Mbps` | `None`
* **Different Product Lines, Same Brand (`pair_id=5108805#25440891`):**
  * Left: `Cooler Master MasterCase H500 RGB Case` | brand=`Cooler Master` | `149 AUD`
  * Right: `Cooler Master MasterLiquid ML120R RGB All In One Liquid Cooler` | brand=`Cooler Master` | `99.98 GBP`

### Easy Negatives (`label = 0, is_hard_negative = False`)
* **Unrelated Products (`pair_id=93018058#74516430`):**
  * Left: `Swiss Military Hanowa 06-6278.04.001.07 Navalus Damen 36mm 10ATM` | `598,00 лв BGN`
  * Right: `Epson T596 Light Light Black 350 ml` | brand=`EPSON` | `157.79 EUR`

---

## 4. Model Numbers, Package Quantities & Measurement Units

Across the 2,817 unique products in `train_large`:
* **Alphanumeric model tokens in `title`:** **1,973 / 2,817 (70.04%)** (e.g., `TL-WN781ND`, `B550-F`, `Z390-I`, `T2U`)
* **Measurement units in `title` + `description`:** **1,576 / 2,817 (55.95%)**
  * Top units: `gb` (859), `mm` (711), `tb` (331), `mb` (312), `mhz` (203), `m` (196), `mbps` (178), `g` (177), `ghz` (136), `v` (121), `w` (112), `ml` (105)
* **Explicit pack/quantity cues:** **315 / 2,817 (11.18%)**

**Implication:** Model-number token overlap/conflict is just as critical as unit/quantity normalization (`gb`, `tb`, `mm`, `g`, `kg`, `ml`, `pack`).

---

## 5. Compatibility with Procurement Application

* **Strengths:** Real-world messy titles, genuine multi-store price differences, hard negatives requiring fine-grained model/spec discrimination, and strong alignment with **IT/electronics & office hardware procurement**.
* **Gap:** Only ~0.04% grocery/FMCG; the data is **not** wholesale grocery invoices.
* **Actionable Framing:** Position MatchIQ's primary real-world use case as **multi-supplier IT, electronics, and business equipment procurement** (and evaluate on held-out WDC products), while using clean synthetic **sample supplier CSVs** (electronics + office/FMCG) for the interactive Streamlit business demo—clearly separating benchmark evaluation from the demo catalogues.

---

## 6. Missingness Analysis (`train_large`)

### Individual Product Level (`n = 2,817` unique IDs)
| Attribute | Missing Count | Missing % |
|---|---:|---:|
| `title` | 0 | **0.00%** |
| `price` | 194 | **6.89%** |
| `priceCurrency` | 269 | **9.55%** |
| `description` | 744 | **26.41%** |
| `brand` | 1,786 | **63.40%** |

### Product-Pair Level (`n = 19,607` pairs)
| Attribute | Both Present | One Present | Both Missing |
|---|---:|---:|---:|
| `title` | 19,607 (100.00%) | 0 (0.00%) | 0 (0.00%) |
| `price` | 17,061 (87.01%) | 2,396 (12.22%) | 150 (0.77%) |
| `priceCurrency` | 16,033 (81.77%) | 3,305 (16.86%) | 269 (1.37%) |
| `description` | 11,059 (56.40%) | 6,805 (34.71%) | 1,743 (8.89%) |
| `brand` | **2,857 (14.57%)** | **8,598 (43.85%)** | **8,152 (41.58%)** |

---

## 7. Price Formatting & Comparability

* **Parsing issues:** Out of 2,623 non-null product price strings:
  * `2` unparseable strings
  * `42` values `<= 0` (e.g., `-1.00`)
  * `21` extreme values `> 100,000` (up to `4,736,850.00`, largely due to currencies like HUF/INR/CLP or scraping noise)
  * Formatting quirks: scientific notation (`2.3E1`, `1.629E5`) and comma decimals with currency symbols (`598,00 лв`).
* **Top currencies:** `EUR` (20.70%), `USD` (16.40%), `GBP` (15.19%), `AUD` (9.69%), `CAD` (3.23%), `PLN` (2.63%), `SEK` (2.09%), plus 20+ other currencies.
* **Comparability in matching pairs (`label = 1, n = 8,339`):**
  * Both have valid `> 0` price: **6,976 (83.66%)**
  * **Same currency:** **1,246 (14.94%)** (median `rel_price_diff` = `0.163`, 90th percentile = `0.915`, `276` pairs `> 0.50`)
  * **Different currencies:** **5,351 (64.17%)**
* **Design Decision:** Relative price difference (`rel_price_diff`) must only be computed when `priceCurrency_left == priceCurrency_right` (and both prices `> 0`); otherwise mark as `currency_mismatch / unavailable` and impute/encode cleanly.

---

## 8. Identifier, Cluster & Pair Overlap Across Official Splits

Checking `id_left`/`id_right`, `cluster_id_left`/`cluster_id_right`, and undirected `pair_id` against `train_large` (`2,817` IDs, `500` clusters, `19,607` pairs):

| Target Split | Unique IDs | Unique Clusters | ID Overlap vs Train | Cluster Overlap vs Train | Exact Pair Overlap |
|---|---:|---:|---:|---:|---:|
| `valid_large` | 1,000 | 500 | **0 (0.00%)** | **500 (100.00%)** | **0** |
| `rnd000un_gs` | 1,000 | 500 | **0 (0.00%)** | **500 (100.00%)** | **0** |
| `rnd050un_gs` | 1,000 | 500 | **274 (27.40%)** | **250 (50.00%)** | **148** |
| `rnd100un_gs` | 1,000 | 500 | **0 (0.00%)** | **0 (0.00%)** | **0** |

* **Within-split duplicates:** `0` duplicate undirected pairs in any split.
* **Key Evaluation Protocol Finding:**
  * `rnd100un_gs` (4,500 pairs) has **0% ID overlap, 0% cluster overlap, and 0% pair overlap** with `train_large` — making it a **strictly leakage-free unseen-product test set** (`19,607` train vs `4,500` test $\approx$ **81.3% / 18.7%**, closely matching the 80:20 guideline!).
  * `rnd000un_gs` can be reported as a secondary **seen-product-catalogues** benchmark (new offers for known products), while **`rnd100un_gs` is our primary leakage-free test benchmark**. `rnd050un_gs` should **not** be used as a primary test set because 148 exact pairs overlap with `train_large`.

---

## 9. Mapping to the 60-Step Academic Guidelines

| Guideline Steps | How MatchIQ Satisfies Them Cleanly |
|---|---|
| **Steps 1–8** (Problem, Target, >=500 rows, >=2 Modalities) | Binary classification (`label` $\in \{0,1\}$); 19,607 train + 4,500 valid + 4,500 test pairs; Text (`title`, `description`) + Structured (`brand`, `price`, `priceCurrency`, extracted specs). |
| **Steps 9–16** (Pandas load, EDA, missing/duplicates, cleaning) | Load `.json.gz`, inspect shapes/types, verify 0 pair duplicates, normalize multi-format prices (`2.3E1`, `598,00 лв`) & clean text without destroying model numbers. |
| **Steps 17–20** (Missing values, outliers, encoding, scaling) | Impute/flag missing `brand`/`description`/`price`; clip extreme `price` & `rel_price_diff` outliers; `OneHotEncoder` on `brand_status` (`match/mismatch/missing`) & `currency_status`; `StandardScaler` on numeric pair features. |
| **Steps 21–22, 26–27** (Text cleaning, TF-IDF, Feature Eng, Fusion) | Word + Char n-gram TF-IDF cosine & token overlap + model-number/unit extraction + horizontal fusion (`ColumnTransformer` / `hstack`) with structured pair features. |
| **Steps 23–25** (EDA + >=5 visualizations + 3 observations) | Class balance, missingness heatmap, currency/price distribution, domain breakdown, hard-negative vs positive similarity distributions. |
| **Steps 28–38** (80/20 split, >=3 ML models, metrics, Joblib) | Leakage-safe `train_large` vs `rnd100un_gs` (~81/19, 0% cluster overlap) + `valid_large` tuning; Logistic Regression, Random Forest, HistGradientBoosting (+ non-ML baseline); Accuracy, Precision, Recall, F1, Confusion Matrix; `joblib` export. |
| **Steps 39–55** (4-tab Streamlit App) | Tab 1: Batch Procurement Matcher; Tab 2: Quick Pair Checker (structured + text inputs + Predict); Tab 3: EDA & Dataset Preview; Tab 4: Model Comparison & Ablation. |
