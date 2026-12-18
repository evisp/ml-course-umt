# Block 1 · Cases

<p class="block-sub">Ten cases on metrics, costs, missing data, leakage, splits and uncertainty.</p>

Each case gives you a situation and asks three things about it: what the idea is (**Recall**, 2 points), what the numbers show (**Analyse**, 3 points), and what you would do (**Transfer**, 3 points). That is the shape of every exam question. None of the cases uses a course dataset; the ideas are the same everywhere.

!!! tip "How to use this"
    Write all three steps **before** you open anything. Use the formulas given with each case; you do not need to know them by heart. Then read the answer, and pay most attention to *what earns the marks*. Arguing about the answers with a classmate is better than reading them twice.

<span class="level-badge level-recall">Recall · 2</span> <span class="level-badge level-analyse">Analyse · 3</span> <span class="level-badge level-transfer">Transfer · 3</span> · the [formula sheet](formulas.md) has everything on one page.

---

## Metrics and decisions { .section-label }

### Case 1 · Ninety-seven percent, and useless <span class="week-badge">Week 01</span> <span class="week-badge">Week 04</span> { data-toc-label="Case 1 · Ninety-seven percent, and useless" }

A factory wants to predict which of its 2,000 machines will fail next month, so they can be inspected first. Last month, 60 machines failed. Two models were checked against what happened.

| | Model A: "nothing fails" | Model B |
|---|:--:|:--:|
| Machines flagged | 0 | 150 |
| … of which really failed (TP) | 0 | 42 |
| Flagged, did not fail (FP) | 0 | 108 |
| Failed, not flagged (FN) | 60 | 18 |
| Not flagged, did not fail (TN) | 1,940 | 1,832 |

!!! abstract "Formulas you can use"
    Accuracy \( = \frac{TP + TN}{\text{all}} \) · Precision \( = \frac{TP}{TP + FP} \) · Recall \( = \frac{TP}{TP + FN} \) · Lift \( = \frac{\text{precision}}{\text{positive rate}} \)

<p class="step"><span class="level-badge level-recall">a · Recall · 2</span> Say what precision and recall mean for this factory, in words a maintenance manager would understand.</p>

<p class="step"><span class="level-badge level-analyse">b · Analyse · 3</span> Calculate accuracy, precision and recall for both models. Which model wins on accuracy, and why?</p>

<p class="step"><span class="level-badge level-transfer">c · Transfer · 3</span> The plant manager says: "Model A is more accurate, so we keep it." Reply in three or four sentences, and say which number you would put in front of the manager instead.</p>

??? tip "Hint"
    How often does a machine fail at all? What does a model score if it simply bets on the common answer?

??? success "A strong answer"
    **a.** Precision: of the machines we send an inspector to, how many really were about to fail. Recall: of the machines that failed, how many we had warned about.

    **b.** Model A: accuracy \(1{,}940 / 2{,}000 = 0.97\), recall 0, precision undefined (it never flags anything). Model B: accuracy \((42 + 1{,}832) / 2{,}000 = 0.937\), precision \(42 / 150 = 0.28\), recall \(42 / 60 = 0.70\). Model A wins on accuracy only because 97% of machines do not fail, and it simply agrees with the majority.

    **c.** Model A catches none of the failures, which is the only thing the factory wants it for; its 97% is the positive rate turned upside down. Model B finds 70% of the failures by inspecting 150 machines. I would show the manager the share of inspected machines that really failed, 28%, against 3% if inspectors picked machines at random: a lift of \(0.28 / 0.03 \approx 9.3\). Put simply: each inspection with Model B is about nine times as likely to find a failing machine.

    **What earns the marks.** a (2): both terms, each tied to inspections and failures. b (3): all five numbers correct, and the 97% linked to the 3% failure rate. c (3): says why accuracy is the wrong question here, proposes precision, recall or lift with the no-skill reference, and states it in the manager's terms.

    **Common wrong turn.** Proposing F1 or balanced accuracy "because the classes are imbalanced" without saying what it tells the manager.

### Case 2 · Is the alarm worth it? <span class="week-badge">Week 04</span> { data-toc-label="Case 2 · Is the alarm worth it?" }

A payment company screens 2,000 transactions a day. On a typical day 100 are fraudulent. The model flags 200: 60 of them are fraud, 140 are not. It misses 40 frauds. Checking a flagged transaction costs €5. A missed fraud costs €40. A fraud that is caught costs nothing beyond the check.

!!! abstract "Formulas you can use"
    Cost \( = \text{flagged} \times c_{\text{check}} + FN \times c_{\text{miss}} \) · Break-even precision \( = \frac{c_{\text{check}}}{c_{\text{miss}}} \) · Top-\(k\) recall \( \le \frac{k}{\text{positives}} \)

<p class="step"><span class="level-badge level-recall">a · Recall · 2</span> What is a false positive and a false negative here, and what does each one cost?</p>

<p class="step"><span class="level-badge level-analyse">b · Analyse · 3</span> Calculate precision, recall and accuracy. Then calculate the daily cost of using the model, and of flagging nothing.</p>

<p class="step"><span class="level-badge level-transfer">c · Transfer · 3</span> Above what precision does a flag pay for itself? The team now says it can check only 100 transactions a day. How do you decide which 100, and what happens to precision and recall?</p>

??? tip "Hint"
    Flagging one transaction costs €5 for certain, and saves €40 only if it really is fraud.

??? success "A strong answer"
    **a.** A false positive is a genuine transaction we check for nothing: it costs €5. A false negative is a fraud we let through: it costs €40.

    **b.** Precision \(60 / 200 = 0.30\), recall \(60 / 100 = 0.60\), accuracy \((60 + 1{,}760) / 2{,}000 = 0.91\). Flagging nothing has accuracy 0.95, higher than the model. Cost with the model: \(200 \times €5 + 40 \times €40 = €2{,}600\). Cost of flagging nothing: \(100 \times €40 = €4{,}000\). The model saves €1,400 a day while having **lower** accuracy.

    **c.** A flag pays when its chance of being fraud is above \(5 / 40 = 0.125\). The model's 0.30 is well above that, so flagging is worth it. With room for only 100 checks, take the 100 transactions with the highest scores: the threshold is set by capacity, not by 0.5. The top 100 are a subset of today's 200 flags, so they hold at most the same 60 frauds: recall can only stay at 0.60 or fall. Precision should rise, because the top of the ranking is the most reliable part; if, say, 45 of the 100 are fraud, precision is 0.45. I would measure precision among those 100 each week and check it stays above 0.125.

    **What earns the marks.** a (2): both errors named with their costs. b (3): the three metrics, both costs, and the remark that the cheaper option has the lower accuracy. c (3): the break-even number with its meaning, the top-100 rule, and a correct direction for both precision and recall.

    **Common wrong turn.** Keeping the threshold at 0.5 and asking the team to check "as many as they can". The capacity should decide the threshold.

### Case 3 · Same model, calmer month <span class="week-badge">Week 04</span> { data-toc-label="Case 3 · Same model, calmer month" }

An early-warning model flags customers likely to need urgent support. At its current threshold it catches 70% of real cases (recall 0.70) and wrongly flags 10% of customers who do not need help (false-alarm rate 0.10). Every warning costs €10 of staff time. A missed case costs €40.

The model was tuned in a busy month, when 12% of 10,000 customers needed help. This month only 4% do. The model ranks customers exactly as well as before.

!!! abstract "Formulas you can use"
    \( TP = \text{recall} \times \text{positives} \) · \( FP = \text{false-alarm rate} \times \text{negatives} \) · Precision \( = \frac{TP}{TP + FP} \) · Cost \( = (TP + FP) \times c_{\text{warn}} + FN \times c_{\text{miss}} \) · Break-even precision \( = \frac{c_{\text{warn}}}{c_{\text{miss}}} \)

<p class="step"><span class="level-badge level-recall">a · Recall · 2</span> What is the difference between precision and the false-alarm rate? Which of the two depends on how common the positive class is?</p>

<p class="step"><span class="level-badge level-analyse">b · Analyse · 3</span> For both months, calculate TP, FP, precision, and the cost of using the model compared with warning nobody.</p>

<p class="step"><span class="level-badge level-transfer">c · Transfer · 3</span> Nothing about the model changed. Explain why its value did, and say what you would put in place so this is noticed early.</p>

??? tip "Hint"
    Fewer customers need help, so the same false-alarm rate is applied to many more customers who do not.

??? success "A strong answer"
    **a.** The false-alarm rate is counted among the negatives: of those who did not need help, how many we warned. Precision is counted among the warnings: of those we warned, how many needed help. Precision depends on the positive rate; recall and the false-alarm rate do not.

    **b.** Busy month: 1,200 positives, 8,800 negatives. \(TP = 840\), \(FP = 880\), precision \(840 / 1{,}720 = 0.49\). Cost with the model \(1{,}720 \times €10 + 360 \times €40 = €31{,}600\), against \(1{,}200 \times €40 = €48{,}000\) for warning nobody.

    Calm month: 400 positives, 9,600 negatives. \(TP = 280\), \(FP = 960\), precision \(280 / 1{,}240 = 0.23\). Cost with the model \(1{,}240 \times €10 + 120 \times €40 = €17{,}200\), against \(400 \times €40 = €16{,}000\) for warning nobody. **The model now costs more than doing nothing.**

    **c.** The break-even precision is \(10 / 40 = 0.25\). In the busy month every warning was right about half the time; in the calm month only 23% of warnings are right, just below break-even, so each warning on average loses money. The threshold was fixed for a world with 12% positives. I would monitor the positive rate and the precision of the warnings every week, re-choose the threshold on recent data when they move, and, if staff time is fixed, warn a fixed number of customers each week instead of everyone above a fixed score.

    **What earns the marks.** a (2): both definitions by what they are counted over, and precision named as the one that depends on prevalence. b (3): correct counts, precisions and costs for both months. c (3): the mechanism (same false-alarm rate, more negatives), break-even precision, and a concrete monitoring or re-tuning step.

    **Common wrong turn.** "The model got worse, retrain it on more data." Its ranking is unchanged; the decision built on it is what broke.

## Data and leakage { .section-label }

### Case 4 · Missing values that talk <span class="week-badge">Week 02</span> <span class="week-badge">Week 03</span> { data-toc-label="Case 4 · Missing values that talk" }

A lender has 20,000 past loan applications and wants to predict default. Overall, 10.3% defaulted. Four columns have gaps.

| Column | Missing | Default rate when missing | Default rate when present |
|---|:--:|:--:|:--:|
| `monthly_income` | 18% | 21% | 8% |
| `years_at_job` | 4% | 10.3% | 10.3% |
| `previous_loans` | 0% | – | 10.3% |
| `second_phone` | 62% | 10.5% | 10.0% |

!!! abstract "Formulas you can use"
    How many times as likely \( = \frac{\text{rate when missing}}{\text{rate when present}} \)

<p class="step"><span class="level-badge level-recall">a · Recall · 2</span> Name three ways to handle a column with missing values, and say why any value used to fill gaps must be computed after the split.</p>

<p class="step"><span class="level-badge level-analyse">b · Analyse · 3</span> For each column, what does the table tell you about the gaps? How many times as likely to default is an applicant who left income blank? What would happen to the data if you dropped every row with any missing value?</p>

<p class="step"><span class="level-badge level-transfer">c · Transfer · 3</span> Choose a treatment for each column. Then: a new online form makes income optional, and half of all applicants now leave it blank. What happens to your model, and what would you do?</p>

??? tip "Hint"
    A gap can be information. Ask whether the people who left it blank behave differently.

??? success "A strong answer"
    **a.** Drop the rows, drop the column, or fill the gaps (with a median, the most common value, or a model), optionally adding a column that says "this was missing". A fill value is learned from data, so it must be computed on the training rows only and applied unchanged to validation and test; otherwise information from those rows enters training.

    **b.** `monthly_income`: the gaps are informative. Applicants who left it blank default \(21 / 8 \approx 2.6\) times as often. `years_at_job`: few gaps, and they look unrelated to default. `previous_loans`: complete. `second_phone`: mostly missing and unrelated to default; it is probably an optional field few people fill in. Dropping every row with a gap would remove **at least 62%** of the data (all rows without a second phone), and would remove most of the high-risk blank-income applicants with it.

    **c.** `monthly_income`: fill with the training median **and** add a `income_missing` indicator, so the model can use the gap itself. `years_at_job`: fill with the training median; an indicator is optional. `previous_loans`: nothing. `second_phone`: drop the column. All of it inside a pipeline fitted on training data.

    With the new form, a blank income no longer means what it meant in training. Before, leaving it blank was rare and risky; now half of ordinary applicants do it. The indicator will push many safe applicants towards "risky". I would track the share of missing income in new applications, expect the model's flags to jump when the form changed, and retrain or drop the indicator once enough applications under the new form have known outcomes.

    **What earns the marks.** a (2): three treatments and the reason for fitting after the split. b (3): income identified as informative with the 2.6 ratio, the two harmless columns identified, and the 62% loss. c (3): a sensible choice per column with the indicator for income, and the explanation that the meaning of "missing" has changed, with a monitoring or retraining step.

    **Common wrong turn.** Filling income with the mean and stopping there. That hides exactly the signal the table shows.

### Case 5 · Known at the moment of prediction? <span class="week-badge">Week 01</span> <span class="week-badge">Week 03</span> { data-toc-label="Case 5 · Known at the moment of prediction?" }

A hospital wants to predict, **at the moment a patient is admitted**, whether the stay will last more than seven days, so that beds can be planned. A colleague proposes these features.

| # | Feature |
|:--:|---|
| 1 | Patient's age |
| 2 | Admitting department |
| 3 | Number of tests ordered during the stay |
| 4 | Day of the week of admission |
| 5 | Average stay length in the admitting department |
| 6 | Diagnosis code recorded at discharge |
| 7 | Whether the patient was moved to intensive care |
| 8 | Number of the patient's previous admissions |

<p class="step"><span class="level-badge level-recall">a · Recall · 2</span> State the test for whether a feature may be used. What is the difference between a feature computed from the row itself and one learned from many rows?</p>

<p class="step"><span class="level-badge level-analyse">b · Analyse · 3</span> Sort the eight features into three groups: usable as they are, usable only if computed from training rows (or from the past), and forbidden.</p>

<p class="step"><span class="level-badge level-transfer">c · Transfer · 3</span> A model with feature 3 scores far better than one without it. Explain why that is no good. Then the hospital asks for a second prediction, made **24 hours after admission**. Which features change group?</p>

??? tip "Hint"
    For each feature, ask: at the moment of admission, does this value exist yet?

??? success "A strong answer"
    **a.** A feature may be used only if its value is known at the moment the prediction is made. A row-wise feature comes from the row itself and does not change however the data is split; a learned feature is computed from many rows, so which rows are used decides its value, and it must come from training rows only.

    **b.** Usable as they are: 1 (age), 2 (department), 4 (day of week). Learned or historical, usable if computed correctly: 5 (department average, from training rows only), 8 (previous admissions, counting only admissions **before** this one). Forbidden: 3 (tests during the stay), 6 (discharge diagnosis), 7 (moved to intensive care). All three happen after admission, and all three partly **are** the length of stay.

    **c.** Long stays have more days on which tests are ordered, so the test count contains the answer. The model looks excellent on historical data and will fail on the first real patient, who has no tests yet at admission. For a prediction 24 hours in: the tests ordered **in the first 24 hours**, and whether the patient went to intensive care **in the first 24 hours**, become usable, if they are cut at that moment. The discharge diagnosis stays forbidden. The moment of prediction decides the feature list, so the two models need different lists.

    **What earns the marks.** a (2): the moment-of-prediction test and the row-wise/learned distinction. b (3): all eight placed correctly, with the "only before this admission" condition on feature 8. c (3): the reason feature 3 leaks, and a correct revised list for the 24-hour prediction with the cut-off condition.

    **Common wrong turn.** Calling feature 3 "overfitting". The model generalises fine to data that has the feature; such data just will not exist when the prediction is needed.

### Case 6 · Fitted on the wrong rows <span class="week-badge">Week 03</span> { data-toc-label="Case 6 · Fitted on the wrong rows" }

```python
df["income"] = df["income"].fillna(df["income"].median())
df[num_cols] = StandardScaler().fit_transform(df[num_cols])
df["city_rate"] = df.groupby("city")["defaulted"].transform("mean")

train, valid, test = split_by_time(df)
model = LogisticRegression().fit(train[features], train["defaulted"])
```

In one small city there are five applications. Four are in the training period and none of them defaulted. The fifth is in the test period, and it defaulted.

<p class="step"><span class="level-badge level-recall">a · Recall · 2</span> Which of the first three lines learn something from the data? What is wrong with doing that before the split?</p>

<p class="step"><span class="level-badge level-analyse">b · Analyse · 3</span> What value of <code>city_rate</code> does the test application get, and what value would it get if the rate were computed honestly? Rank the three lines by how much damage they do, and say why.</p>

<p class="step"><span class="level-badge level-transfer">c · Transfer · 3</span> Describe how you would rewrite this so the mistake cannot happen. Then: an application arrives from a city that has never appeared before. What should <code>city_rate</code> be?</p>

??? tip "Hint"
    Whose label is inside the small city's rate?

??? success "A strong answer"
    **a.** All three learn from the data: a median, a mean and standard deviation per column, and a default rate per city. Computed before the split, each one has seen validation and test rows, so information from rows the model should never see is already in the training features.

    **b.** Leaked: \(1 / 5 = 0.20\), and that 1 is the test application's own label. Honest, from the four training rows only: \(0 / 4 = 0\). The test row is scored with a feature that contains its own answer. Ranking: `city_rate` does by far the most damage, because each city is small and a single row's label moves its rate a lot. The median and the scaler barely move when a few thousand test rows are added to tens of thousands, so their leak is real but small.

    **c.** Put all three steps in a pipeline (an imputer, a scaler, and a target encoder for city) together with the model, split first, fit the pipeline on training rows only, and only call `transform` / `predict` on validation and test. A new city has no history, so it should get the overall training default rate, or a rate pulled strongly towards it; a good target encoder does this for small and unseen groups automatically.

    **What earns the marks.** a (2): all three steps identified as learned, and the reason. b (3): 0.20 against 0, the observation that the row's own label is in its feature, and the ranking with the "small groups" reason. c (3): the pipeline fitted after the split, and the overall-rate answer for a new city.

    **Common wrong turn.** Saying "data leakage" and stopping. The marks are for saying whose information leaked and how much it matters.

### Case 7 · The join that grew <span class="week-badge">Week 02</span> { data-toc-label="Case 7 · The join that grew" }

```python
patients = pd.read_csv("patients.csv")          # one row per patient, with `readmitted`
visits = pd.read_csv("visits.csv")              # one row per visit
prescriptions = pd.read_csv("prescriptions.csv") # one row per prescription

df = patients.merge(visits, on="patient_id").merge(prescriptions, on="patient_id")
rate = df["readmitted"].mean()
```

A tiny version of the data has three patients.

| Patient | Readmitted | Visits | Prescriptions |
|---|:--:|:--:|:--:|
| P1 | no | 1 | 1 |
| P2 | no | 2 | 1 |
| P3 | yes | 3 | 4 |

<p class="step"><span class="level-badge level-recall">a · Recall · 2</span> What is the <i>grain</i> of a table? What is the grain of <code>patients</code>, and of <code>df</code>?</p>

<p class="step"><span class="level-badge level-analyse">b · Analyse · 3</span> How many rows does <code>df</code> have for this tiny data? What is <code>rate</code>, and what is the true share of patients readmitted?</p>

<p class="step"><span class="level-badge level-transfer">c · Transfer · 3</span> Fix the code, including a check that would have caught the problem. The team also wants a feature "number of prescriptions" for a model that predicts readmission at discharge. How must it be built?</p>

??? tip "Hint"
    Joining on `patient_id` pairs every visit with every prescription of the same patient.

??? success "A strong answer"
    **a.** The grain is what one row represents. `patients` has one row per patient. `df` has one row per (visit, prescription) pair of a patient, which is not a meaningful unit at all.

    **b.** Rows: P1 \(1 \times 1 = 1\), P2 \(2 \times 1 = 2\), P3 \(3 \times 4 = 12\), so 15 rows. `rate` \(= 12 / 15 = 0.80\). The true share of patients readmitted is \(1 / 3 \approx 0.33\). Patients with many visits and prescriptions, who are often the sickest, are counted many times over.

    **c.** Bring each table to one row per patient before joining: count visits per patient, count (or summarise) prescriptions per patient, then merge onto `patients`, and `assert len(df) == len(patients)` after each merge. The prescriptions feature must count only prescriptions written **up to the moment of discharge** of the visit being predicted, not later ones, otherwise the count partly records what happened after the prediction.

    **What earns the marks.** a (2): the definition, and both grains. b (3): 15 rows, 0.80 against 0.33, and why the error leans towards sick patients. c (3): aggregate-then-join with a row-count check, and the time cut-off on the feature.

    **Common wrong turn.** `df.drop_duplicates("patient_id")`. It keeps one arbitrary row and throws the other visits away silently.

## Splits and honest evaluation { .section-label }

### Case 8 · Who is on both sides of the split? <span class="week-badge">Week 02</span> { data-toc-label="Case 8 · Who is on both sides of the split?" }

A software company has 50,000 support tickets from 4,000 customers over three years. It wants to predict which **new** tickets will be escalated to an engineer. The same model was evaluated four ways.

| Split | Score on held-out tickets |
|---|:--:|
| Random 80/20 | 0.71 |
| By customer (no customer on both sides) | 0.63 |
| By time (train on earlier months, test on the last three) | 0.60 |
| By time **and** by customer | 0.55 |

<p class="step"><span class="level-badge level-recall">a · Recall · 2</span> In one sentence each, say what a random, a grouped and a time-based split protect against.</p>

<p class="step"><span class="level-badge level-analyse">b · Analyse · 3</span> Explain what each drop in score measures: from random to grouped, from random to time, and to the last row.</p>

<p class="step"><span class="level-badge level-transfer">c · Transfer · 3</span> Which number would you report if the model will score next month's tickets from **existing** customers? And if the company is launching in a new country, where every customer is new?</p>

??? tip "Hint"
    Will the model, once in use, have seen tickets from the same customer before? Will it have seen the future?

??? success "A strong answer"
    **a.** A random split protects against nothing in particular: it only checks the model on rows it has not trained on. A grouped split keeps the same customer out of both sides, so the model cannot score well by recognising a customer. A time split trains on the past and tests on the future, as the model will be used.

    **b.** Random to grouped (0.71 → 0.63): about 0.08 came from recognising customers seen in training. Random to time (0.71 → 0.60): about 0.11 came from learning on the same months it was judged on, and from changes over time it never had to face. The last row (0.55) removes both advantages at once.

    **c.** Existing customers next month: the time split, **0.60**. In use, the model will have seen these customers' earlier tickets, so recognising a customer is legitimate; seeing the future is not. New country: time **and** customer, **0.55**, because every customer will be new and the tickets will come later. The right split is decided by how the model will be used, so the same model can have two honest numbers for two uses.

    **What earns the marks.** a (2): the three splits and what each protects against. b (3): each gap attributed to the right advantage. c (3): two different choices, each justified by how the model will be used.

    **Common wrong turn.** Always choosing the strictest split. Stricter is not more honest if it removes information the model will really have.

### Case 9 · The score that fell <span class="week-badge">Week 02</span> <span class="week-badge">Week 04</span> { data-toc-label="Case 9 · The score that fell" }

A team predicts which online orders will be returned. They tried 40 model configurations and kept the one with the best validation score. Validation used January orders; test used June orders.

| | Validation (January) | Test (June) |
|---|:--:|:--:|
| PR AUC | 0.91 | 0.62 |
| Share of orders returned | 18% | 9% |
| Orders | 300 | 300 |

!!! abstract "Formulas you can use"
    No-skill PR AUC \( = \) positive rate · Lift \( \approx \frac{\text{PR AUC}}{\text{positive rate}} \)

<p class="step"><span class="level-badge level-recall">a · Recall · 2</span> What PR AUC does a model with no skill get? Why does picking the best of 40 configurations on one validation set flatter its score?</p>

<p class="step"><span class="level-badge level-analyse">b · Analyse · 3</span> Calculate the lift on validation and on test. What do the numbers say about the drop from 0.91 to 0.62?</p>

<p class="step"><span class="level-badge level-transfer">c · Transfer · 3</span> What would you report, and what would you change in how the next model is chosen? Then suppose a second project shows the same drop with the **same** return rate in both periods. Give the two most likely causes and one check for each.</p>

??? tip "Hint"
    PR AUC is not on the same scale when the positive rate changes.

??? success "A strong answer"
    **a.** A model with no skill gets a PR AUC equal to the positive rate. Choosing the best of 40 on 300 orders picks partly the configuration that was luckiest on those 300; its score is the maximum of many noisy numbers, and will be lower on new data.

    **b.** Validation lift \(0.91 / 0.18 \approx 5.1\). Test lift \(0.62 / 0.09 \approx 6.9\). Relative to chance, the model did **better** in June. Most of the drop comes from returns being half as common in June, which lowers every model's PR AUC, not from the model failing.

    **c.** I would report the test PR AUC together with its no-skill reference (0.62 against 0.09) or the lift, and say the two periods have different return rates. Next time I would use more validation data or several validation periods to choose among 40 configurations, so that the choice is less about luck.

    Same return rate, same drop: (1) **the selection effect** on a small validation set; check by refitting the top five configurations on a second validation period and seeing whether the winner stays on top. (2) **leakage in the training or validation pipeline**, such as a feature or fill value computed over all data; check every learned step is fitted on training rows only and every feature exists at prediction time. A change in what drives returns between January and June is a third candidate; check by scoring the model month by month.

    **What earns the marks.** a (2): no-skill PR AUC and the selection effect. b (3): both lifts, and the conclusion that the prevalence explains much of the drop. c (3): a fair way to report and a change to model selection, then two causes each with a concrete check.

    **Common wrong turn.** Comparing the two PR AUC values directly as if they were on the same scale.

### Case 10 · Is the improvement real? <span class="week-badge">Week 04</span> { data-toc-label="Case 10 · Is the improvement real?" }

A colleague proposes replacing the current model with a new one. Both were evaluated on the same test set, with 1,000 bootstrap resamples.

| | Score | 95% interval |
|---|:--:|:--:|
| Current model | 0.412 | 0.371 to 0.455 |
| New model | 0.431 | 0.389 to 0.474 |
| Difference, new minus current, on the same resamples | +0.019 | −0.004 to +0.041 |

!!! abstract "Formulas you can use"
    95% bootstrap interval \( = \) 2.5th to 97.5th percentile of the score over the resamples · Paired difference: both models scored on the **same** resamples

<p class="step"><span class="level-badge level-recall">a · Recall · 2</span> What does a bootstrap do, and what does a 95% interval tell you?</p>

<p class="step"><span class="level-badge level-analyse">b · Analyse · 3</span> What do the two separate intervals say? What does the interval of the difference say? Why is the interval of the difference the one to use?</p>

<p class="step"><span class="level-badge level-transfer">c · Transfer · 3</span> Do you replace the model? What else would you ask before deciding? Would your answer change if the difference interval were +0.006 to +0.031?</p>

??? tip "Hint"
    The two models are scored on the same orders. A hard sample is hard for both.

??? success "A strong answer"
    **a.** A bootstrap resamples the test set with replacement many times and recomputes the score each time, to see how much the score would move on a different sample of the same kind. A 95% interval is the range that holds the middle 95% of those scores.

    **b.** The separate intervals overlap heavily, but that alone does not settle anything: much of their width comes from which cases happen to be in the sample, and that affects both models the same way. The paired interval removes that shared variation, so it is narrower and answers the actual question. Here it runs from −0.004 to +0.041: it includes zero, so the data cannot rule out that the new model is no better.

    **c.** Not yet. I would ask whether the new model was chosen after looking at this test set (then the comparison is not honest), whether it is better on the slices that matter, and what it costs to run and maintain. If the paired interval were +0.006 to +0.031, the improvement would be real but small; I would replace the model if the gain is worth the cost of the switch and holds on the important slices.

    **What earns the marks.** a (2): resampling and the meaning of the interval. b (3): overlap alone is not the test, why pairing narrows the interval, and the conclusion from zero inside. c (3): a decision with the test-reuse question and at least one practical consideration, and the changed decision for the second interval.

    **Common wrong turn.** "The intervals overlap, so there is no difference." Overlapping separate intervals do not prove that.

---

## After this set { .section-label }

<div class="outcomes">
  <div class="outcome"><b>Mark yourself step by step.</b> If you lose marks mostly in <b>a</b>, reread the week. If mostly in <b>b</b>, redo the calculation with the formula sheet open. If mostly in <b>c</b>, practise saying what you would <i>do</i>, not just what is true.</div>
  <div class="outcome"><b>Change one fact and answer again.</b> Halve the positive rate, double the cost of a miss, make every customer new. Step c on the exam is exactly that.</div>
  <div class="outcome"><b>Try them on your own project.</b> Ask cases 2, 5 and 8 about your Project 1 question, and see whether your answers hold.</div>
</div>

**Next:** [Block 2 cases](block-2.md) · [formula sheet](formulas.md) · [the exam format](index.md)
