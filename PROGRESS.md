# MatchIQ — Project Progress (`PROGRESS.md`)

**Last Updated:** 2026-12-17  
**Current Phase:** Phase 5A — Part 1 Complete (Final Model Frozen & Operating Thresholds Analyzed) $\rightarrow$ Stopped for Approval before Final `X_test_16` Evaluation

---

## Completed Work
- **Phases 1–4C:** Completed (`MatchIQ.ipynb` Steps 1–34).
- **Final Model Selection Decision:** Frozen **16-feature `GradientBoostingClassifier`** (`random_state=42`) as the primary final model (`valid F1 = 0.5638`, `valid ROC-AUC = 0.9082`).
- **Phase 5A — Part 1 (STEP 35: Operating Threshold Selection on `X_valid_16`):**

| Threshold | Accuracy | Precision | Recall | F1-Score | TP | FP | Predicted Matches |
|---:|---:|---:|---:|---:|---:|---:|---:|
| **0.65** *(Academic F1)* | 0.8876 | 0.4955 | 0.6540 | **0.5638** | 327 | 333 | 660 |
| **0.70** | 0.9020 | 0.5591 | 0.5580 | 0.5586 | 279 | 220 | 499 |
| **0.75** *(>=60% Prec)* | 0.9096 | **0.6183** | 0.4860 | 0.5442 | 243 | 150 | 393 |
| **0.80** | 0.9098 | **0.6546** | 0.3980 | 0.4950 | 199 | 105 | 304 |
| **0.85** *(>=70% Prec)* | 0.9098 | **0.7156** | 0.3120 | 0.4345 | 156 | 62 | 218 |
| **0.90** | 0.9024 | 0.7652 | 0.1760 | 0.2862 | 88 | 27 | 115 |
| **0.95** *(Limited support)* | 0.8907 | 0.9000 | 0.0180 | 0.0353 | 9 | 1 | 10 |

  - **Highest-Recall Operating Points by Minimum Precision:**
    - Precision $\ge 60\%$: `t = 0.75` (`Precision = 0.6183`, `Recall = 0.4860`, `243` TP / `150` FP)
    - Precision $\ge 70\%$: `t = 0.85` (`Precision = 0.7156`, `Recall = 0.3120`, `156` TP / `62` FP)
    - Precision $\ge 80\%$: `t = 0.92` (`Precision = 0.8108`, `Recall = 0.1200`, `60` TP / `14` FP — `74` predicted matches, smaller support)
  - `X_test_16` (`rnd100un_gs`) remains **strictly reserved**.

---

## Pending Approval (Before Phase 5A Part 2: Final Test Evaluation)
1. Confirm retaining **`0.65`** as the academic classification threshold (`Non-Match` below `0.65`) and selecting **`0.85`** (or `0.80`) as the **"Likely Match"** threshold for the Streamlit 3-band workflow:
   - `score >= 0.85` $\rightarrow$ **Likely Match** (`71.56%` val precision)
   - `0.65 <= score < 0.85` $\rightarrow$ **Needs Manual Review**
   - `score < 0.65` $\rightarrow$ **Non-Match**
2. Once approved, proceed to **Phase 5A Part 2** (single final evaluation on `X_test_16`), then **Phase 5B** (`joblib` export + inference verification), then **Phase 5C** (Streamlit app + sample electronics catalogues).
