# Class Syllabus & Coding Style Summary (`CLASS_CONTEXT.md`)

Extracted from `mini project/SL/` and `ml/` (including `ml/multimodel analysis/JishnuMadhu.ipynb`) so all collaborators (Jishnu, ChatGPT, Antigravity) stay aligned with what was taught in class and what teachers expect in the viva.

---

## 1. Supervised Classification Algorithms Taught in Class
- **Linear / Margin:** `LogisticRegression`, `SVC` (Support Vector Machine)
- **Tree & Ensemble:** `DecisionTreeClassifier` (with `plot_tree` & `GridSearchCV`), `RandomForestClassifier` (with `feature_importances_`), `AdaBoostClassifier`, `GradientBoostingClassifier`, `XGBClassifier` (`xgboost`), `CatBoost` / `LightGBM` (notes)
- **Probabilistic / Instance-Based:** `GaussianNB`, `MultinomialNB`, `KNeighborsClassifier` (KNN)
- **Class Imbalance Methods:** `RandomOverSampler`, `RandomUnderSampler`, `SMOTE`, `ADASYN` (`imblearn`)

## 2. Standard Preprocessing, NLP & Evaluation Tools Taught
- **Data Exploration:** `df.head()`, `df.tail()`, `df.shape`, `df.columns`, `df.dtypes`, `df.info()`, `df.describe()`, `df.isnull().sum()`, `df.duplicated().sum()`, `value_counts(dropna=False)`
- **Visualizations:** `matplotlib.pyplot` and `seaborn` (`countplot`, `barplot`, `heatmap`, feature importance bar charts) + `WordCloud`
- **Preprocessing & Pipelines:** `StandardScaler`, `LabelEncoder`, `OneHotEncoder`, `Pipeline`
- **NLP Pipeline (`NLP/` folder):** Lowercasing $\rightarrow$ punctuation/regex cleaning $\rightarrow$ tokenization (`nltk.word_tokenize`) $\rightarrow$ stopword removal (`nltk.corpus.stopwords`) $\rightarrow$ lemmatization (`WordNetLemmatizer`) $\rightarrow$ `CountVectorizer` / `TfidfVectorizer` (including `ngram_range`), plus `Ngrams_WordCloud_NER.ipynb` and `spacy.ipynb`
- **Unsupervised Learning (`UL/` folder):** `KMeans`, Hierarchical Clustering, `DBSCAN`, `PCA`, Apriori association rules *(not needed for MatchIQ's supervised classification, though `KMeans` / `PCA` are familiar if ever referenced)*
- **Evaluation:** `accuracy_score`, `precision_score`, `recall_score`, `f1_score`, `classification_report`, `confusion_matrix`, `roc_auc_score`
- **Model Saving:** `joblib.dump` / `joblib.load`

## 3. Coding Style Expected by Teachers
- Clear, step-by-step code (`STEP 1`, `STEP 2`, ...), readable variable names, and inline comments explaining *why* each step is done.
- Straightforward `Pandas` + `Scikit-learn` + `Joblib` + `Streamlit` code—no heavy software engineering abstractions or unexplained advanced math.

## 4. How MatchIQ Simplifies to Match Class Style
- **3 Class-Taught Models:** `LogisticRegression`, `RandomForestClassifier`, and `GradientBoostingClassifier` (plus a simple TF-IDF cosine threshold baseline).
- **Simple, Explainable Pair Features:** Word TF-IDF cosine similarity, character TF-IDF cosine similarity, token overlap, model-number/unit match & conflict flags, `brand_status` (`OneHotEncoder`), `currency_status` (`OneHotEncoder`), and `rel_price_diff` (`StandardScaler` + outlier clipping).
- **No `TruncatedSVD`, no transformer embeddings, no complex probability calibration, no over-engineered candidate blocking** (simple TF-IDF top-K for small supplier CSVs).
