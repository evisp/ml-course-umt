# How linear models work

!!! abstract "At a glance"
    **What this is:** a reference for the three linear models this course uses, written for someone who has not fitted one before.
    **Read it:** before Week 5, or whenever a week page assumes something you have not met.
    **Each section:** the idea from five bookings, what it is doing, how to call it, the knobs that matter, how it fails, and what you can honestly say about it.
    **Companion page:** [How tree-based models work](tree-models.md)

## Who this is for

If "fit a linear regression" already means something concrete to you, skim the **calling it** and **how it fails** blocks and move on.

If it does not, start at section 1 and work the five bookings with a pen. You can check every number, and by the end of that section you will have done by hand what `LinearRegression` does in one line.

## Which one to reach for

| You are predicting | Use | Read the coefficients as |
|---|---|---|
| a number | **linear regression** | units of the thing you are predicting |
| yes or no | **logistic regression** | multipliers on odds |
| either, with more columns than you have data for | **ridge** or **lasso** | the same, but shrunk towards zero |

All three are the same machine underneath: multiply each column by a number, add them up. What changes is what happens to the total.

---

## 1. Linear regression { .section-label }

### The idea

Here are five real bookings from the training split.

| Guests | Nights | Booked ahead | Rate per night |
|--:|--:|--:|--:|
| 2 | 3 | 56 days | €95.38 |
| 2 | 2 | 18 days | €107.00 |
| 4 | 5 | 42 days | €210.00 |
| 3 | 5 | 10 days | €169.00 |
| 2 | 2 | 180 days | €100.00 |

Guess a rule. Say every booking starts at €50 and each guest adds €25. Work out what that predicts, and how far off it is:

| Guests | Predicted | Actual | Off by |
|--:|--:|--:|--:|
| 2 | €100.00 | €95.38 | +4.62 |
| 2 | €100.00 | €107.00 | −7.00 |
| 4 | €150.00 | €210.00 | −60.00 |
| 3 | €125.00 | €169.00 | −44.00 |
| 2 | €100.00 | €100.00 | 0.00 |

Average miss: **€23.12**.

Now guess again. Start lower, charge more per guest: €40 plus €30 a guest. Average miss: **€20.12**. Better.

![Two guesses and the fitted line, with each booking's miss drawn as a stick](../assets/images/03-models-optimization/ref-linear-fit-light.svg#only-light)
![Two guesses and the fitted line, with each booking's miss drawn as a stick](../assets/images/03-models-optimization/ref-linear-fit-dark.svg#only-dark)

Each stick is one booking's miss. A better guess makes the sticks shorter on average. The third panel is where a proper search ends up for these five bookings: an average miss of €5.88.

You have just done three things with names:

- the rule `€40 + €30 × guests` is a **model**
- the two numbers in it are **parameters**, written \(w_0\) and \(w_1\)
- the single number that scores a whole set of guesses is a **loss**

Keep going — try €45 and €28, then €38 and €32 — and you are doing by hand what fitting does. Fitting is only this, done properly: find the parameters with the smallest loss.

### What it is actually doing

The loss almost everyone uses squares each miss before averaging:

\[
\text{loss}(w_0, w_1) = \frac{1}{n}\sum_{i}\big(w_0 + w_1 x_i - y_i\big)^2
\]

Squaring does two jobs. It stops a miss of −60 cancelling out a miss of +60, and it makes a miss of 60 count four times as much as a miss of 30, rather than twice. The second one matters: squared error cares much more about your worst predictions than your typical ones.

For this loss there is a formula for the best parameters. You do not have to search. `LinearRegression` solves it directly, which is why it returns instantly on 76,000 rows.

??? note "The algebra, if you want it"
    Write the columns as a matrix \(X\) with a column of ones for the intercept, and the targets as \(y\). The loss is \(\lVert Xw - y\rVert^2\). Differentiate with respect to \(w\), set it to zero, and you get the **normal equation**:

    \[
    w = (X^\top X)^{-1} X^\top y
    \]

    That inverse is the catch. It costs roughly \(p^3\) for \(p\) columns, and it does not exist at all if two columns are exact copies of each other. sklearn avoids both problems by using a least-squares solver rather than inverting anything, but the behaviour near that failure is the same, and section 1's **how it fails** is about exactly that.

    Week 6 is about what you do when there is no formula.

### Calling it

Always inside a pipeline, so the preprocessing is fitted on training rows only.

```python
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LinearRegression
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder

model = Pipeline([
    ("prep", ColumnTransformer([
        ("num", SimpleImputer(strategy="median"), NUMERIC),
        ("cat", OneHotEncoder(handle_unknown="ignore", drop="first"), CATEGORICAL),
    ])),
    ("model", LinearRegression()),
])

model.fit(train[NUMERIC + CATEGORICAL], train["target"])
```

To get the coefficients back out with their names attached:

```python
names = [n.split("__", 1)[1] for n in model[:-1].get_feature_names_out()]
coefficients = pd.Series(model[-1].coef_, index=names)
print(model[-1].intercept_)
```

### The knobs that matter

There are almost none, and that is worth knowing: plain linear regression has nothing to tune. If a result is bad, the answer is different columns, not different settings.

| Parameter | What it does | What to use |
|---|---|---|
| `fit_intercept` | whether to fit \(w_0\) | leave it `True` unless you have centred the target yourself |
| `positive` | forces all coefficients ≥ 0 | only when negative values would be nonsense |

Scaling is not a parameter but it belongs here. Linear regression does not *need* scaled inputs to fit correctly — but it needs them for the coefficients to be comparable with each other, and it needs them for ridge and lasso to behave at all.

### How it fails

**Two columns that say the same thing.** The coefficients split the credit between them, arbitrarily, and neither one means what you think.

!!! hotel "What a redundant column does"
    `total_guests` is `adults + children + babies`. Fit the rate on adults and children alone:

    | | adults | children | total_guests |
    |---|--:|--:|--:|
    | without `total_guests` | **+€22.16** | +€37.43 | — |
    | with `total_guests` | **+€8.65** | +€23.90 | +€13.45 |

    The model is just as good either way. But "an adult is worth €22.16" became "an adult is worth €8.65" because a column that already contains adults took two thirds of the credit. Nothing warned you.

**One extreme row.** Squared error cares about the worst miss, so a single strange booking pulls the whole line towards it. The file's one €5,400 booking moves the fitted intercept by over a euro on its own, among four thousand rows.

**Curvature.** A straight line charges the same amount for the tenth night as for the first. If the real relationship bends, the model cannot see it — it will find the best straight line through a curve and report no complaint.

**Extrapolation.** Ask about a booking with twelve guests when the training data stops at five, and you get a number. It will be confident and it will be invented.

### How to read it

A coefficient is **the change in the target for one more unit of that column, holding everything else in the model still.**

All of that sentence matters:

- *the change in the target* — in euros here, so `+€9.26` for an adult means euros a night, not a percentage
- *one more unit* — of that column's units, so a coefficient on `lead_time` is per day and one on `adults` is per person; they are not comparable until you scale
- *holding everything else still* — which is why the adults coefficient moved when `total_guests` arrived, and why adding one column changes all the others

And one thing a coefficient is not: **a cause.** The model says bookings with children cost €14.01 more than otherwise-identical bookings without them, in this data. It does not say children are charged more. Bookings with children are family rooms in August, and the coefficient has quietly absorbed all of it.

??? question "Check yourself"
    A model predicting nightly rate has a coefficient of `−0.32` on `total_nights`. What does it say, and what does it not say?

    **It says:** holding the other columns in the model still, each extra night is associated with a rate 32 cents lower per night. Longer stays get slightly better rates.

    **It does not say:** that extending a booking by a night would reduce the price by 32 cents. That is a claim about what happens when you intervene, and nothing here tested an intervention.

---

## 2. Logistic regression { .section-label }

### The idea

Cancellation is yes or no, so try the same machine on it and watch it break.

A weighted sum of columns can come out as −400 or 1,300. A probability cannot. So you cannot use the total directly — you have to squash it into the range 0 to 1 first.

The squashing function takes any number and returns something between 0 and 1. Large positive numbers go to nearly 1, large negative numbers go to nearly 0, and zero goes to exactly 0.5:

![A straight line runs past 0 and 1; the S-curve squashes the same weighted sum into range](../assets/images/03-models-optimization/ref-logistic-squash-light.svg#only-light)
![A straight line runs past 0 and 1; the S-curve squashes the same weighted sum into range](../assets/images/03-models-optimization/ref-logistic-squash-dark.svg#only-dark)

That is the whole difference. Same weighted sum, pushed through that curve. A few values are worth knowing by heart: a sum of 0 gives 0.50, ±2 gives 0.12 or 0.88, and by ±4 you are already at 0.02 or 0.98.

### What it is actually doing

The squashing function is the **sigmoid**, \(\sigma(z) = 1/(1+e^{-z})\), and the weighted sum \(z\) is not a probability — it is the **log-odds**.

Odds are the probability of the thing divided by the probability of not-it. A 25% chance is odds of 1 to 3, or 0.33. Logistic regression is linear in the *logarithm* of those odds, which is what makes the coefficients readable: exponentiate one, and you get a multiplier on odds.

The loss changes too. Squared error is the wrong tool for a probability, so logistic regression minimises **log loss**, which punishes confident wrong answers very hard — predicting 0.99 for something that did not happen costs far more than predicting 0.6.

??? note "Why not squared error here"
    Two reasons. Squared error on a sigmoid gives a loss surface that is not a bowl, so the search can get stuck. And it barely punishes confident mistakes: being wrong by 0.99 against 0.6 is a difference the squared loss treats as merely somewhat worse, while log loss treats it as catastrophic. Log loss is also the negative log-likelihood, which is where it comes from.

    There is no formula for the minimum. Logistic regression is always fitted by searching, which is Week 6.

### Calling it

```python
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler

model = Pipeline([
    ("prep", ColumnTransformer([
        ("num", Pipeline([("impute", SimpleImputer(strategy="median")),
                          ("scale", StandardScaler())]), NUMERIC),
        ("cat", OneHotEncoder(handle_unknown="ignore", drop="first"), CATEGORICAL),
    ])),
    ("model", LogisticRegression(max_iter=3000)),
])

model.fit(train[NUMERIC + CATEGORICAL], train["target"])

probabilities = model.predict_proba(valid[NUMERIC + CATEGORICAL])[:, 1]
```

Note `predict_proba(...)[:, 1]` — column 1 is the probability of the positive class. Use `predict()` only when you have chosen a threshold deliberately, because it silently uses 0.5, and Week 4 is four sections on why 0.5 is rarely the right one.

### The knobs that matter

| Parameter | What it does | What to try |
|---|---|---|
| `C` | inverse of the regularisation strength — **smaller means more shrinkage** | 1.0, then 0.1 and 10 |
| `class_weight` | re-weights a rare class | `"balanced"`, but check it against a threshold change first |
| `max_iter` | how long the search gets | raise it until the convergence warning stops |
| `solver` | which search algorithm | the default, unless you have a reason |

`C` is backwards from what you expect, and it catches everyone once. Low `C` is a strong penalty.

### How it fails

**Unscaled inputs.** Here it is not cosmetic. `lead_time` runs 0 to 737 and `is_repeated_guest` is 0 or 1, so the search takes tiny steps in one direction and huge ones in another. You get a convergence warning, or worse, you get a result with no warning that has not actually converged.

**Classes that separate perfectly.** If some column cleanly divides cancelled from not-cancelled, the best fit pushes its coefficient towards infinity. You will see an enormous odds multiplier and a model that cannot generalise. This usually means a leak — [the dataset page](dataset.md) has the one in this data.

**Reading odds as probabilities.** Covered below, and it is the most common mistake in print.

### How to read it

Exponentiate a coefficient and you get what it multiplies the **odds** by:

```python
names = [n.split("__", 1)[1] for n in model[:-1].get_feature_names_out()]
odds = pd.Series(np.exp(model[-1].coef_[0]), index=names)
```

A multiplier above 1 raises the odds, below 1 lowers them, and 1 changes nothing.

The trap is that the same multiplier means very different things depending on where you start:

| Starting probability | As odds | After ×2 | Back as a probability |
|--:|--:|--:|--:|
| 1% | 0.0101 | 0.0202 | **2.0%** |
| 10% | 0.111 | 0.222 | **18.2%** |
| 50% | 1.00 | 2.00 | **66.7%** |

Doubling the odds added one point to a 1% chance and seventeen points to a 10% one. So "non-refundable multiplies the odds by 190" is a precise statement, and "non-refundable makes it 190 times more likely" is wrong.

And remember the scaling. If the numeric columns went through `StandardScaler`, a coefficient is **per one standard deviation**, not per unit. `×1.56` on lead time means per 119 days, not per day — so always report the standard deviation next to it.

??? question "Check yourself"
    A model gives `market_segment_Corporate` an odds multiplier of 0.39. Two questions: what does it say, and would you expect that number to stay the same if you removed `lead_time` from the model?

    **It says:** corporate bookings have 0.39 times the odds of cancelling that the reference segment does — about 60% lower odds — holding everything else in the model still.

    **No.** Corporate bookings are made closer to arrival than group bookings, and short lead times cancel less. Take `lead_time` out and the corporate coefficient absorbs some of that effect, so it moves further from 1.

---

## 3. Ridge, lasso and regularisation { .section-label }

### The idea

One-hot encoding `country`, `agent` and `company` on this dataset produces **749 columns** — 734 if you drop the first level of each, as the code above does. Many of them appear in a handful of bookings, and a model with 734 numbers to choose has enough freedom to fit the noise in them.

The giveaway is in the coefficient list.

!!! hotel "The loudest numbers in the model"
    Fit the rate model on all the at-booking columns and sort the coefficients by size. The top of the list is not what you would hope:

    | Column | Coefficient | Bookings it was fitted from |
    |---|--:|--:|
    | `agent_426` | **+€125.00** | 3 |
    | `agent_307` | +€118.00 | 13 |
    | `company_307` | +€110.70 | 18 |
    | `company_311` | +€85.50 | 2 |

    Out of 76,593 training bookings. The model's six largest numbers are all administrative codes, and two of them rest on fewer than twenty rows. Nothing about a guest, a room or a date appears until further down.

    None of this is a bug. The model was asked to minimise error and did, and with three bookings to go on it will happily say whatever fits those three.

Regularisation changes what the model is trying to do. Instead of only minimising the error, it minimises the error **plus a penalty on the size of the coefficients**. A coefficient of €125 now has to be worth €125 of error reduction, and one fitted from three rows will not be.

### What it is actually doing

Two penalties, and the difference between them is the whole point.

| | Penalty | Effect |
|---|---|---|
| **Ridge** | sum of squared coefficients | shrinks everything towards zero, keeps everything |
| **Lasso** | sum of absolute coefficients | shrinks, and sets some to **exactly** zero |
| **Elastic net** | a mix of both | shrinks, zeroes some, handles correlated groups better |

![As the penalty grows, ridge shrinks every coefficient towards zero while lasso sets them to zero one at a time](../assets/images/03-models-optimization/ref-regularisation-paths-light.svg#only-light)
![As the penalty grows, ridge shrinks every coefficient towards zero while lasso sets them to zero one at a time](../assets/images/03-models-optimization/ref-regularisation-paths-dark.svg#only-dark)

Lasso's ability to zero a coefficient outright makes it a feature selector: fit it, look at what survived, and you have a shorter list of columns. Ridge never does this — it will give a useless column a tiny coefficient rather than no coefficient.

??? note "Why lasso zeroes and ridge does not"
    The squared penalty's gradient shrinks as the coefficient approaches zero, so the pull towards zero fades and never quite gets there. The absolute penalty's gradient has the same size all the way down, so it keeps pulling until the coefficient hits zero exactly and stays there. That is also why lasso has no closed-form solution and is fitted by a different algorithm.

### Calling it

```python
from sklearn.linear_model import Lasso, Ridge

ridge = Pipeline([("prep", preprocessor), ("model", Ridge(alpha=1.0))])
lasso = Pipeline([("prep", preprocessor), ("model", Lasso(alpha=0.1))])
```

For classification it is the same idea through `C`:

```python
LogisticRegression(C=0.1, max_iter=3000)          # ridge-style, the default
LogisticRegression(C=0.1, penalty="l1", solver="liblinear")   # lasso-style
```

### The knobs that matter

| Parameter | What it does | What to try |
|---|---|---|
| `alpha` | penalty strength — **larger means more shrinkage** | sweep by powers of ten: 0.01, 1, 100, 1000 |
| `l1_ratio` | elastic net's mix of the two penalties | 0.5 to start |

One sweep across powers of ten, scored on validation, tells you more than any amount of guessing. And `alpha` and `C` run in opposite directions, which is worth writing on a sticky note: **large alpha and small C both mean more shrinkage.**

### How it fails

**Unscaled inputs make it meaningless.** The penalty adds up coefficient sizes, so a column measured in days and a column measured in 0-or-1 contribute incomparably. Without scaling you are penalising the choice of units. This is not a nicety — it silently produces the wrong model.

**Tuning on test.** `alpha` is chosen on validation, like every other decision in this course.

**Expecting it to help when you have plenty of data.** This is the one most people are not told.

!!! hotel "When the penalty buys nothing"
    Ridge on the nightly rate, sweeping `alpha`, R² on validation, at four training sizes:

    | Training rows | α=0.01 | α=1 | α=10 | α=100 | α=1000 | Spread |
    |---|--:|--:|--:|--:|--:|--:|
    | 500 | 0.176 | 0.307 | **0.368** | 0.313 | 0.172 | **0.196** |
    | 2,000 | 0.317 | 0.359 | **0.392** | 0.361 | 0.258 | 0.134 |
    | 10,000 | 0.372 | 0.383 | 0.399 | **0.399** | 0.337 | 0.062 |
    | 76,327 | 0.379 | 0.390 | 0.398 | **0.411** | 0.405 | 0.032 |

    At 500 rows the wrong `alpha` costs you half your R². At 76,327 rows the whole sweep moves the score by 0.032, which is close to noise.

    Regularisation buys you what more data would have bought you. When you already have the data, it buys very little. Week 7 is built on this table.

### How to read it

Shrunk coefficients are still readable in the same units, but they are **biased on purpose** — deliberately too small, in exchange for being more stable. Do not quote a ridge coefficient as an estimate of a real-world effect.

What lasso is good for is the list it keeps:

```python
kept = coefficients[coefficients != 0]
print(f"{len(kept)} of {len(coefficients)} columns survived")
```

That list is useful and should be treated with suspicion in one specific way: when two columns say nearly the same thing, lasso keeps one and drops the other more or less by coin flip. A column scoring zero is not evidence that it does not matter.

---

## 4. What the three have in common { .section-label }

- **They are one machine.** Multiply, add, and then either stop (regression), squash (logistic), or penalise the size of the multipliers (ridge and lasso).
- **They need scaling** — for comparable coefficients, for the search to converge, and for any penalty to mean anything.
- **They live in a pipeline.** The imputer, the encoder and the scaler all learn from data, so they are fitted on training rows and applied to the rest.
- **They are the only models in this course you can read end to end.** Week 8's models predict better and tell you much less.
- **They assume each column acts the same way everywhere.** August adds the same amount whether you are at the seaside or in the city. That one sentence is behind every limitation above, and it is what [tree models](tree-models.md) exist to escape.

## Quick reference

| | |
|---|---|
| Predicting a number | `LinearRegression()` |
| Predicting yes or no | `LogisticRegression(max_iter=3000)` |
| Probabilities, not labels | `predict_proba(X)[:, 1]` |
| Too many columns | `Ridge(alpha=...)`, or `Lasso` if you want a shorter list |
| Penalty strength | `alpha` up, or `C` down — both mean more shrinkage |
| Coefficients with names | `model[:-1].get_feature_names_out()` |
| Logistic coefficient → odds | `np.exp(coef)` |
| Scaled numeric coefficient | is per standard deviation, not per unit |
| Always | scale the numeric columns, inside the pipeline |
| Never | quote a coefficient as a cause |

## Resources

- [scikit-learn: linear models](https://scikit-learn.org/stable/modules/linear_model.html) — the full parameter lists
- [Calculus for ML](../06-reference/calculus.md) — what minimising a loss means
- [How tree-based models work](tree-models.md) — the companion page
- [Week 05 · Fit](week-05-linear-models.md) — these models on the hotel data, with the numbers
- [Week 06 · Trees, forests & the gap](week-06-trees-forests.md) — where ridge and lasso meet the gap between training and validation
