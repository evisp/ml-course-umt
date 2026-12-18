# How tree-based models work

!!! abstract "At a glance"
    **What this is:** a reference for the three tree-based models this course uses, written for someone who has not fitted one before.
    **Read it:** before Week 8, or whenever a week page assumes something you have not met.
    **Each section:** the idea from ten bookings, what it is doing, how to call it, the knobs that matter, how it fails, and what you can honestly say about it.
    **Companion page:** [How linear models work](linear-models.md)

## Who this is for

A linear model says *each column is worth the same amount everywhere.* August adds €53.67 whether you are at the seaside or in the city. Tree models exist to escape that sentence, and they do it by asking questions instead of adding things up.

If you have never fitted one, start at section 1 and work the ten bookings with a pen. By the end of it you will have grown a decision tree by hand.

## Which one to reach for

| | Use | Why |
|---|---|---|
| You need to **show someone** how the model decides | **a single tree**, depth 3 or 4 | you can print it and read the path |
| You want a **solid result with almost no tuning** | **a random forest** | hard to break, few decisions |
| You want the **best score** | **gradient boosting** | usually wins, needs a validation set |

All three are built from the same piece: a question that splits the data in two.

---

## 1. Decision tree { .section-label }

### The idea

Ten real bookings from the training split. Four of them were cancelled.

| Booked ahead | Nights | Deposit | Cancelled? |
|--:|--:|---|:--|
| 4 days | 1 | No Deposit | no |
| 7 days | 3 | No Deposit | no |
| 44 days | 3 | Non Refund | **yes** |
| 86 days | 7 | No Deposit | no |
| 93 days | 3 | No Deposit | no |
| 94 days | 6 | No Deposit | no |
| 130 days | 4 | No Deposit | no |
| 257 days | 2 | No Deposit | **yes** |
| 305 days | 2 | Non Refund | **yes** |
| 323 days | 4 | No Deposit | **yes** |

Taken together, 4 out of 10 cancelled. If you had to guess for a new booking with nothing else to go on, 40% is all you have.

Now split them. Ask one question: **was it booked more than 100 days ahead?**

| | Bookings | Cancelled | Rate |
|---|--:|--:|--:|
| Booked under 100 days ahead | 6 | 1 | **17%** |
| Booked 100 days or more ahead | 4 | 3 | **75%** |

One question, and instead of one useless 40% you have two groups that are each more decided than the pile you started with. That is a decision tree with one split.

Keep going. Take the six on the left and split them again — on nights, on deposit type, on anything. Take the four on the right and do the same. Stop when a group is too small to be worth splitting, or when it is pure enough. The tree is the set of questions you asked.

![A two-level decision tree shown as questions, and as straight cuts through the same ten bookings](../assets/images/03-models-optimization/ref-tree-cuts-light.svg#only-light)
![A two-level decision tree shown as questions, and as straight cuts through the same ten bookings](../assets/images/03-models-optimization/ref-tree-cuts-dark.svg#only-dark)

Here it is two levels deep. On the left are the questions. On the right is the same tree as lines cut through the bookings. Every question is one straight cut, and every leaf is a box. It is drawn with only two columns, days ahead and nights, so it fits on a flat picture. With `deposit_type` allowed, the left side would split on that instead, because the one cancellation there is the only non-refundable booking.

To predict a new booking you answer its questions from the top and read the rate off whichever group you land in.

### What it is actually doing

The only real question is *which split*. The tree tries every column at every possible cut point and picks the one that leaves the two sides most decided.

"Most decided" needs a number. The usual one for classification is **gini impurity** — for a group where a fraction \(p\) cancelled, it is \(2p(1-p)\). It is 0 when every booking in the group did the same thing, and 0.5 when they are split half and half.

Work it out for the split above:

| | Rate | Gini |
|---|--:|--:|
| All ten, before splitting | 4/10 | **0.480** |
| Booked under 100 days ahead | 1/6 | 0.278 |
| Booked 100 days or more ahead | 3/4 | 0.375 |

Weight the two sides by how many bookings are in them: \((6 \times 0.278 + 4 \times 0.375)/10 = 0.317\).

So this split took impurity from 0.480 to **0.317**, an improvement of 0.163. The tree computes that for every column and every cut point, keeps the best one, and then does the whole thing again inside each side. Greedy, and recursive.

??? note "Gini, entropy, and regression"
    **Gini impurity**, \(1 - \sum_k p_k^2\), which for two classes is \(2p(1-p)\). The default, and fastest.

    **Entropy**, \(-\sum_k p_k \log_2 p_k\). Almost always picks the same splits as gini. Not worth worrying about.

    **For regression** there is no impurity, so the tree minimises **variance** instead: pick the split that leaves each side's target values closest to their own average. Same algorithm, different score.

    "Greedy" means it takes the best split available now and never reconsiders. A pair of splits that would have been better together but worse individually never gets found. That is a genuine weakness and nobody fixes it — they build many trees instead.

### Calling it

Tree models want **ordinal** codes, not one-hot: a tree can split a single coded column many times, so turning 160 countries into 160 columns only makes it slower.

```python
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OrdinalEncoder
from sklearn.tree import DecisionTreeClassifier

preprocessor = ColumnTransformer([
    ("num", SimpleImputer(strategy="median"), NUMERIC),
    ("cat", Pipeline([
        ("fill", SimpleImputer(strategy="constant", fill_value="none")),
        ("code", OrdinalEncoder(handle_unknown="use_encoded_value",
                                unknown_value=-1, min_frequency=30)),
    ]), CATEGORICAL),
])

model = Pipeline([
    ("prep", preprocessor),
    ("model", DecisionTreeClassifier(max_depth=4, random_state=42)),
])
model.fit(train[NUMERIC + CATEGORICAL], train["target"])
```

`min_frequency=30` groups categories appearing fewer than 30 times into one "rare" code. Without it, `agent` alone brings 274 codes and most of them carry a handful of rows.

To read the tree out:

```python
from sklearn.tree import export_text
print(export_text(model[-1], feature_names=NUMERIC + CATEGORICAL, max_depth=3))
```

No scaling anywhere. A tree asks *is this value above that one*, and the answer does not change if you multiply the column by a hundred.

### The knobs that matter

| Parameter | What it does | What to try |
|---|---|---|
| `max_depth` | how many questions deep | 3 to 8; leave it `None` only to see what happens |
| `min_samples_leaf` | smallest group a split may create | 20 to 100 on data this size |
| `max_leaf_nodes` | a cap on total groups | an alternative to `max_depth`, often better behaved |
| `class_weight` | re-weights a rare class | `"balanced"` if the positive rate is very low |

`max_depth` and `min_samples_leaf` do the same job from opposite ends, and setting one sensibly is usually enough.

### How it fails

**It overfits instantly if you let it.** This is not a mild effect.

!!! hotel "What happens with no depth limit"
    The same tree on the same data, validation PR AUC:

    | | PR AUC | Lift |
    |---|--:|--:|
    | depth 3 | 0.673 | 1.69 |
    | depth 8 | **0.818** | **2.05** |
    | no limit | 0.589 | 1.48 |

    An unlimited tree scores **worse than a tree of depth 3**. It grows until nearly every leaf holds one booking, gets those bookings exactly right, and has learned nothing transferable. The depth limit is not a refinement — it is the thing that makes a tree work at all.

The same thing, on a picture you can see:

![The same points fitted by trees of depth 2, depth 5 and no limit](../assets/images/03-models-optimization/ref-tree-overfit-light.svg#only-light)
![The same points fitted by trees of depth 2, depth 5 and no limit](../assets/images/03-models-optimization/ref-tree-overfit-dark.svg#only-dark)

Depth 2 can only draw a few big boxes, so it misses the curve. Depth 5 follows it. With no limit the tree keeps cutting until every stray point has a box of its own. It gets every row it has seen right and does no better than depth 2 on rows it has not.

**It is unstable, and the score hides it.** Fit five depth-8 trees on five different samples of 20,000 bookings:

| | |
|---|---|
| PR AUC across the five | 0.801 to 0.819 — a spread of 0.018 |
| Bookings where the five trees **disagree** | **9.2%** |

The score looks reassuringly steady. But nearly one booking in eleven gets a different answer depending on which sample the tree happened to see. If you are going to act on individual predictions, that matters far more than the headline number — and it is the reason the next two sections exist.

**It can only cut straight.** Every split is *one column, above or below one value*. If the real boundary runs diagonally — cancellations rise with lead time *and* fall with special requests together — a tree approximates it with a staircase of straight cuts, and needs a lot of depth to do it.

**It cannot extrapolate.** A tree predicts the average of the training bookings in a leaf. Show it a booking with a longer lead time than anything it has seen and it returns the value from the most extreme leaf it has. It will never predict outside the range it was trained on.

### How to read it

A tree is the only model in the course you can print and follow. `export_text` or `plot_tree` on a depth-3 or depth-4 tree gives you something you can put in front of a hotel manager, and each prediction has a path you can trace: *this booking was non-refundable, booked 200 days out, so it landed in a group where 94% cancelled.*

That is genuinely valuable and it is the main reason to fit a shallow tree even when you intend to use something else. The honest caveat is the instability above: the path explains *this* tree, and a tree fitted on slightly different data may explain itself differently.

??? question "Check yourself"
    A tree splits a group of 100 bookings, 50 of them cancelled, into two groups of 50. One side has 40 cancellations, the other has 10. Did the split help, and by how much?

    Before: \(p = 0.5\), gini \(= 2(0.5)(0.5) = 0.500\).

    Left: \(p = 0.8\), gini \(= 2(0.8)(0.2) = 0.320\). Right: \(p = 0.2\), same arithmetic, \(0.320\).

    Weighted: \((50 \times 0.320 + 50 \times 0.320)/100 = 0.320\).

    **It helped, by 0.180.** Both sides are more decided than the pile it started with — one leaning heavily to cancelled, the other heavily away from it.

---

## 2. Random forest { .section-label }

### The idea

Section 1 ended with a problem: one tree, 9.2% of bookings answered differently depending on the sample.

If a single tree is unreliable in a way that is partly random, grow a lot of them and let them vote. The mistakes that come from one tree's accidental view of the data differ from tree to tree and cancel out in the average. The signal all of them see does not.

But that only works if the trees actually differ. Fit the same algorithm on the same data a hundred times and you get a hundred identical trees, and averaging them buys you nothing. So a forest forces them apart, in two ways at once:

1. **Each tree sees a different sample** — drawn with replacement, same size as the original, so about a third of the rows are missing from each one. This is **bootstrapping**.
2. **Each split considers only a random handful of columns.** Not all of them — a subset, chosen fresh at every split.

The second one is the part people forget, and it is the one that does most of the work. With bootstrapping alone, every tree still picks `deposit_type` as its first split, because it is the strongest column by a distance. The trees stay nearly identical and the average barely improves. Hiding columns at random forces different trees to find different structure.

![Two jagged single trees, each fitted on its own sample, and the smooth average of three hundred](../assets/images/03-models-optimization/ref-forest-average-light.svg#only-light)
![Two jagged single trees, each fitted on its own sample, and the smooth average of three hundred](../assets/images/03-models-optimization/ref-forest-average-dark.svg#only-dark)

Each single tree draws a jagged boundary, and the jags fall in different places because each tree saw different rows. Averaged, the jags cancel, and what is left is the shape they all agreed on.

### What it is actually doing

Fit many trees, each on its own bootstrap sample, each choosing splits from a random subset of columns. To predict, average their probabilities.

That is the whole algorithm. There is nothing sequential about it: every tree is independent, which is why a forest trains on all your cores at once.

??? note "Why about a third of the rows are missing"
    A bootstrap sample draws \(n\) rows from \(n\) with replacement. The chance a given row is never picked is \((1 - 1/n)^n\), which converges to \(1/e \approx 0.368\).

    Those left-out rows are called **out-of-bag**, and sklearn can score on them with `oob_score=True` — a free validation estimate without holding anything back. It is useful, but it is a *random* holdout, so on data with time in it, it will flatter you for exactly the reason Week 2 gave. Use your own split by booking date.

### Calling it

```python
from sklearn.ensemble import RandomForestClassifier

model = Pipeline([
    ("prep", preprocessor),
    ("model", RandomForestClassifier(
        n_estimators=300,
        min_samples_leaf=20,
        n_jobs=-1,
        random_state=42,
    )),
])
```

### The knobs that matter

| Parameter | What it does | What to try |
|---|---|---|
| `n_estimators` | how many trees | 300. More is never worse, only slower |
| `max_features` | columns considered per split | the default `"sqrt"`; raise it if the trees are too weak |
| `min_samples_leaf` | smallest group per tree | 20 to 100 — the main brake on a forest |
| `n_jobs` | cores to use | `-1` |

`n_estimators` is the one parameter here that cannot overfit. Each tree is fitted independently, so adding more only reduces the variance of the average. Stop when it stops helping, which is usually sooner than you expect.

### How it fails

**It is slow and large.** Three hundred unlimited trees on 76,000 bookings is hundreds of megabytes and takes real time to fit. `min_samples_leaf` fixes most of that.

**It still cannot extrapolate.** Averaging trees that each cannot predict outside their training range gives you a model that cannot either.

**Its built-in importances mislead.** See section 5. This is the failure that catches most people, because the attribute is right there and looks authoritative.

**It plateaus.** A forest is a very good default and rarely the best possible answer. On this data it gets to 0.861 where boosting gets to 0.880.

### How to read it

You cannot print three hundred trees. What you get instead is:

- `feature_importances_`, which you should not trust at face value — section 5
- `predict_proba`, which is an average over trees and better behaved than one tree's
- individual trees via `model.estimators_[0]`, which is occasionally interesting and never representative

---

## 3. Gradient boosting { .section-label }

### The idea

A forest grows trees in parallel and averages them. Boosting grows them one at a time, and each new tree works on what the previous ones got wrong.

Work it on five bookings. Here are their nightly rates:

| Guests | Rate |
|--:|--:|
| 2 | €95.38 |
| 2 | €107.00 |
| 4 | €210.00 |
| 3 | €169.00 |
| 2 | €100.00 |

**Round 0.** Start with the stupidest possible model: predict the average, €136.28, for all five. The amounts you are off by — the **residuals** — are:

`−40.90, −29.28, +73.72, +32.72, −36.28`

Average miss: €42.58.

**Round 1.** Now fit a tiny tree to *the residuals*, not to the rates. One split, at three guests or more. On the left it predicts −35.48, on the right +53.22. Add **half** of that to the running prediction. The two-guest bookings drop to €118.53, the larger ones rise to €162.89, and the average miss falls to **€21.29**, down from €42.58.

**Round 2.** Same again, on the new residuals. Average miss: **€13.52**.

**Round 3.** Again. **€11.57**.

![Four rounds of gradient boosting on five bookings, with the misses shrinking each round](../assets/images/03-models-optimization/ref-boosting-rounds-light.svg#only-light)
![Four rounds of gradient boosting on five bookings, with the misses shrinking each round](../assets/images/03-models-optimization/ref-boosting-rounds-dark.svg#only-dark)

Each tree is nearly useless on its own. Together, in sequence, each cleaning up after the last, they halve the error twice. That is gradient boosting.

The "half" matters. That is the **learning rate**, and taking only part of each tree's advice is what stops the sequence lurching after one tree's mistake.

### What it is actually doing

Each round fits a small tree to the gradient of the loss with respect to the current predictions. For squared error that gradient *is* the residual, which is why the arithmetic above is the real algorithm and not a simplification.

For other losses — log loss, for instance — the gradient is something else, and the trees fit that instead. The structure does not change: predict, measure how wrong, fit a tree to the wrongness, add a fraction of it, repeat.

??? note "Why a fraction, and not all of it"
    Adding each tree in full makes the sequence chase the training data hard and overfit within a few dozen rounds. Multiplying by a learning rate of 0.05 or 0.1 means each tree nudges rather than shoves, and you need many more rounds to get anywhere — but where you get is better.

    That makes `learning_rate` and `max_iter` a single trade: halve the rate and you need roughly twice the rounds. Tuning them independently wastes most of your search.

### Calling it

Use `HistGradientBoosting`, not the older `GradientBoosting`. It bins the features first, which makes it dramatically faster, and it handles categorical columns and missing values natively.

```python
from sklearn.ensemble import HistGradientBoostingClassifier

categorical_mask = [False] * len(NUMERIC) + [True] * len(CATEGORICAL)

model = Pipeline([
    ("prep", preprocessor),
    ("model", HistGradientBoostingClassifier(
        learning_rate=0.1,
        max_iter=300,
        early_stopping=True,
        validation_fraction=0.1,
        random_state=42,
        categorical_features=categorical_mask,
    )),
])
```

Two things to notice. The `categorical_features` mask tells it which columns are codes rather than quantities, so it groups category values instead of treating code 7 as larger than code 3. And `early_stopping=True` makes it hold out part of the training data and stop when that stops improving — which saves you tuning `max_iter` by hand.

??? warning "Early stopping splits randomly"
    `validation_fraction` takes a **random** slice of your training rows. On data with time in it that is the mistake Week 2 is about, though a mild version — it is carved out of training only and never touches your real validation set.

    If you want to be strict about it, set `early_stopping=False`, choose `max_iter` against your own time-ordered validation split, and say so in your model card.

### The knobs that matter

| Parameter | What it does | What to try |
|---|---|---|
| `learning_rate` | how much of each tree to take | 0.1, then 0.05 with more rounds |
| `max_iter` | how many trees | 300 with early stopping on |
| `max_leaf_nodes` | how complex each tree may be | 31 is the default and usually fine |
| `min_samples_leaf` | smallest group in a tree | raise it if you are overfitting |
| `l2_regularization` | penalty on leaf values | 0 to start, 1 if it overfits |

### How it fails

**It overfits if nothing stops it.** Unlike a forest, more trees eventually hurts. Early stopping or a tuned `max_iter` is not optional.

**A badly chosen learning rate wastes the run.** Too high and the first few trees overshoot and the rest spend their time correcting. Too low and `max_iter` runs out long before the model has arrived — and it reports no error, just a mediocre score.

**It needs a validation set.** A forest you can more or less fit and trust. Boosting makes a decision — when to stop — that requires data the trees have not seen.

**It still cannot extrapolate.** Same limit as the other two. It is a sum of trees.

### How to read it

Less readable than a forest, because the trees are not interchangeable — tree 200 only makes sense given trees 1 to 199. You have `feature_importances_` with the same caveats as section 5, permutation importance, and SHAP.

If someone needs to see *how* a decision was made, fit a shallow tree alongside it and show them that, while being honest that it is not the model you are using.

### Other boosting libraries

`HistGradientBoosting` is one implementation of boosting among several. The idea is the same in all of them: small trees, added one at a time, each fixing part of what is left. They differ in how each tree is grown and in what is built in to stop it overfitting. The one you will meet most often outside scikit-learn is **XGBoost**.

| | `HistGradientBoosting` | XGBoost |
|---|---|---|
| Comes with | scikit-learn | its own library: `conda install -c conda-forge xgboost` |
| Grows each tree | leaf by leaf, best split first, up to `max_leaf_nodes` | level by level, up to `max_depth` |
| Penalty on leaf values | `l2_regularization`, off by default | `reg_lambda`, on by default |
| Penalty on adding a split | none built in | `gamma`: a split must improve the loss by at least this much |
| Missing values | handled | handled |
| Early stopping | built in, on a random slice of the training rows | `early_stopping_rounds`, on a validation set you pass in, so it can be your time-ordered one |

Most knobs have a counterpart in the other library, under another name:

| The idea | `HistGradientBoosting` | XGBoost |
|---|---|---|
| step size | `learning_rate` | `learning_rate` |
| number of trees | `max_iter` | `n_estimators` |
| size of each tree | `max_leaf_nodes` | `max_depth` |
| smallest group in a leaf | `min_samples_leaf` | `min_child_weight` (similar, not identical) |
| penalty on leaf values | `l2_regularization` | `reg_lambda` |

XGBoost follows the scikit-learn interface, so it goes into the same `Pipeline` as everything else:

```python
from xgboost import XGBClassifier

model = Pipeline([
    ("prep", preprocessor),
    ("model", XGBClassifier(
        n_estimators=500,
        learning_rate=0.1,
        max_depth=6,
        tree_method="hist",
        random_state=42,
    )),
])
```

With the ordinal preprocessor, XGBoost treats each category code as a number and splits it into ranges, exactly as a random forest does.

Two more you will see named: **LightGBM**, close in spirit to `HistGradientBoosting` and built for speed on very large data, and **CatBoost**, built around columns with many categories.

Which one wins? On tables like this one, the difference between libraries is usually small next to the difference between a tuned and an untuned model, or between good and poor features. Week 07 measures it on the hotel data, with the same tuning budget for both.

---

## 4. What all three have in common { .section-label }

- **No scaling.** They compare values to thresholds, and thresholds move with the units.
- **Interactions for free.** A split inside a split is already *August, at the resort* — exactly the thing a linear model needs to be told about explicitly.
- **Curvature for free.** A staircase of enough steps approximates any shape.
- **Missing values are easy.** `HistGradientBoosting` handles them natively; the others need an imputer but are not sensitive to it.
- **They cannot extrapolate.** Every one of them predicts an average of training rows. Outside the range they have seen, they flatten.
- **They are harder to read.** You trade the readable coefficient for the better score, and section 5 is how to get some of it back.

!!! hotel "What the trade is worth here"
    Cancellation, validation PR AUC:

    | | PR AUC | Lift |
    |---|--:|--:|
    | logistic regression | 0.845 | 2.12 |
    | tree, depth 8 | 0.818 | 2.05 |
    | random forest, 300 trees | 0.861 | 2.16 |
    | gradient boosting | **0.880** | **2.21** |

    Boosting beats logistic by 0.035. Real, but not dramatic — and a single tree loses to logistic outright. On the nightly rate the same comparison is far more one-sided, which is why Week 8 has the two tracks compare notes.

---

## 5. How to read a tree model { .section-label }

Three ways to ask which columns matter, answering three different questions.

| | What it actually measures | Where it misleads |
|---|---|---|
| **Impurity importance** | how much the splits on that column reduced impurity, totalled over the forest | columns with more possible split points get more chances to be chosen |
| **Permutation importance** | how much the score drops when you shuffle that column | correlated columns cover for each other, so both look unimportant |
| **SHAP** | how much each column moved **this one prediction** | correlated columns split the credit between them arbitrarily |

`feature_importances_` is the one that is right there in the fitted object, and it is the one to be most careful with.

!!! hotel "Two methods, two answers"
    A 300-tree forest on cancellation. Impurity importance from the model, permutation importance measured on validation:

    | Column | Impurity | Rank | Permutation | Rank |
    |---|--:|--:|--:|--:|
    | `deposit_type` | 0.147 | 1 | 0.157 | 1 |
    | `lead_time` | 0.139 | 2 | 0.051 | 4 |
    | `country` | 0.131 | 3 | 0.103 | 2 |
    | `total_of_special_requests` | 0.064 | 4 | 0.059 | 3 |
    | `agent` | 0.063 | 5 | 0.049 | 5 |
    | **`arrival_day`** | 0.059 | **6** | **−0.000** | **18** |
    | **`arrival_week`** | 0.056 | **7** | **−0.002** | **24** |
    | `arrival_month` | 0.033 | 10 | −0.003 | 25 |

    `arrival_day` — the day of the month a guest arrives — is the **sixth most important column** by impurity and contributes **nothing at all** by permutation. Shuffle it and the score does not move. Same for the week number and the month.

    Nothing is broken. Day-of-month takes 31 values, so a tree has thirty places to cut it and will often find a cut that helps a little on the training rows. Those cuts do not survive contact with new bookings. Impurity importance counts how *often* a column was useful during fitting, not whether it was right.

    Notice that `country` is not the problem, despite having 160 levels — it ranks 3rd on both, so it genuinely matters. The inflation hits the many-valued columns that are **noise**, which is exactly where you would most like to be warned.

**So: never report impurity importance on its own.** It costs three lines to check:

```python
from sklearn.inspection import permutation_importance

result = permutation_importance(
    model, valid[FEATURES], valid["target"],
    scoring="average_precision", n_repeats=5, random_state=42,
)
```

Note it is measured on **validation**, not training — you are asking what the column is worth on data the model has not seen.

### SHAP

Permutation importance tells you what a column is worth across the whole dataset. SHAP tells you what each column contributed to **one particular prediction** — which is what you need when someone asks *why did you flag this booking*.

```python
import shap

explainer = shap.TreeExplainer(model[-1])
values = explainer.shap_values(model[:-1].transform(valid[FEATURES]))

shap.summary_plot(values, feature_names=FEATURES)   # across all bookings
shap.force_plot(explainer.expected_value, values[0]) # one booking
```

It is worth learning, and worth two warnings:

**SHAP explains the model, not the world.** It tells you faithfully how your model arrived at a number. If the model learned something that is not true of hotels, SHAP will explain that with equal confidence.

**A low SHAP value is not evidence that something does not matter.** When two columns carry the same information, they split the credit between them, and both can come out looking minor. `deposit_type`, `lead_time` and `market_segment` are tangled in exactly this way in this data — non-refundable bookings are made 242 days ahead on average against 100 for the rest, and 61.5% of them come through group channels.

??? question "Check yourself"
    A colleague shows you a forest and says `arrival_week` is one of the five most important drivers of cancellation. What do you ask them?

    **Which importance, measured on what.** If it is `feature_importances_` from the fitted model, it is counting split frequency on training rows, and a 53-value column gets many chances to be chosen. Ask for permutation importance on validation. In this data that moves `arrival_week` from 7th to 24th, with an effect of −0.002, meaning shuffling it makes the model very slightly *better*.

---

## Quick reference

| | |
|---|---|
| Show someone how it decides | `DecisionTreeClassifier(max_depth=4)` + `export_text` |
| Good result, little tuning | `RandomForestClassifier(n_estimators=300, min_samples_leaf=20, n_jobs=-1)` |
| Best score | `HistGradientBoostingClassifier(early_stopping=True)` |
| Boosting outside scikit-learn | `XGBClassifier` / `XGBRegressor`, in the same `Pipeline` |
| Encoding | ordinal codes, with `min_frequency` — never one-hot |
| Scaling | not needed, ever |
| Main brake on a tree | `max_depth`, or `min_samples_leaf` |
| Main brake on boosting | `early_stopping`, or `max_iter` chosen on validation |
| Trees that cannot overfit by adding more | only a forest's `n_estimators` |
| Importance | permutation, on validation — not `feature_importances_` |
| All three cannot | predict outside the range they were trained on |

## Resources

- [scikit-learn: decision trees](https://scikit-learn.org/stable/modules/tree.html) and [ensembles](https://scikit-learn.org/stable/modules/ensemble.html)
- [Permutation importance](https://scikit-learn.org/stable/modules/permutation_importance.html) — including sklearn's own write-up of the impurity bias
- [SHAP documentation](https://shap.readthedocs.io/)
- [XGBoost documentation](https://xgboost.readthedocs.io/), including its own list of parameters
- [How linear models work](linear-models.md) — the companion page
- [The dataset](dataset.md) — the splits, the floors, and what the columns mean
