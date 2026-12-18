# Block 1 · Practice set

<p class="block-sub">Thirteen questions on framing, splitting, leakage and honest evaluation.</p>

Every question here comes from something that actually happened in Weeks 1 to 4, on Olist or on the taxi data. The exam will ask the same kinds of question about datasets you have never seen.

!!! tip "How to use this"
    Write your answer **before** you open anything. Then read the worked answer, and pay most attention to *what earns the marks*: that is the part you cannot work out alone. Working through this with a classmate and arguing about the answers is better than reading it twice.

---

## Part A · Concepts { .section-label }

*Short answers about why, not what. Fifteen points on the exam.*

### A1 · The split that flattered <span class="week-badge">Week 02</span>

In Week 1, two simple baselines scored about 1.5 times better than guessing. In Week 2, trained on the past and tested on the following months, the same two baselines scored 1.10 and 1.18. Nothing about the models changed.

Explain where the difference came from, and say which of the two numbers you would put in a report.

??? tip "Hint"
    What does a random split let a model learn from, that a time split does not?

??? success "A strong answer"
    With a random split, training and test rows come from the same months. Anything specific to those months, such as the Black Friday delays or an unusually calm summer, is present on both sides, so a model can rely on it and still look good. Judged that way, the baselines seemed to carry real signal.

    With a time split, the model learns from the past and is judged on months it has never seen. The patterns it leaned on no longer hold at the same strength, and the score falls to roughly 1.1.

    The honest number is the time-split one, because the deployed model will always face the future. The gap between the two is not an error: it is a measurement of how much of the earlier result was borrowed from the test period.

    **What earns the marks:** naming what the random split shares between the two sides, saying that the time split matches how the model will be used, and choosing the lower number with a reason. An answer that says only "the time split is harder" earns little.

    **Common wrong turn:** blaming the models or the amount of data. Both were identical in the two experiments.

### A2 · Ninety-three percent accurate, and useless <span class="week-badge">Week 01</span>

A model that predicts "on time" for every Olist order is right about 93% of the time. Explain why that number is meaningless here, and name a metric that is not, saying what it measures.

??? tip "Hint"
    How often are orders actually late?

??? success "A strong answer"
    Only about 7% of orders arrive late, so a model that never predicts lateness is right 93% of the time while finding none of the orders anyone cares about. Accuracy rewards the majority class, and the majority class is the uninteresting one.

    A metric that works is lift, or the PR AUC it comes from: among the orders the model ranks as most at risk, what share really is late, compared with picking orders at random? A lift of 1 means no better than chance, whatever the class balance.

    Precision and recall at a chosen threshold are also acceptable, provided both are reported: precision alone can be gamed by flagging almost nothing, and recall alone by flagging everything.

    **What earns the marks:** connecting the 93% to the 7% positive rate, naming a metric that is insensitive to class balance, and saying what it measures. Naming a metric without explaining what it tells you earns half.

    **Common wrong turn:** proposing "balanced accuracy" or "F1" as a self-evidently better choice without saying what question it answers.

### A3 · Two kinds of feature <span class="week-badge">Week 03</span>

A music app predicts whether you will skip a song. Two candidate features: *how often this user skips songs*, and *the length of the song in seconds*.

Explain which one can leak and why, and give the rule you would apply to any new feature to decide.

??? tip "Hint"
    Could the value of this feature change if you split the data differently?

??? success "A strong answer"
    The song's length is row-wise: it comes from the song itself, and it is the same number however the data is split. It cannot leak.

    The user's skip rate is learned from many rows. Which rows are used decides the value, and if they include rows from the test set, each test row's own outcome is inside the feature it is judged against. The score improves for the wrong reason.

    The rule: **ask whether the feature's value could change if the data were split differently.** If yes, it is learned, and it must be computed from the training rows only, fitted inside a pipeline so it cannot accidentally see the rest.

    **What earns the marks:** classifying both features correctly, explaining the mechanism (the test row's own outcome enters its own feature), and stating a general rule rather than describing this case.

    **Common wrong turn:** saying the skip rate leaks because it is "about the user". It leaks because of *which rows* it is computed from. Computed from training rows only, the same feature is perfectly legitimate.

### A4 · Scores that are not probabilities <span class="week-badge">Week 04</span>

The Week 4 model gave Olist orders an average score of 0.47, while only 12% of those orders were late. Orders scored above 0.8 were late about a third of the time.

Explain how this can happen, and say what the model can still be used for.

??? tip "Hint"
    What did `class_weight="balanced"` ask the model to do?

??? success "A strong answer"
    The model was fitted with balanced class weights, which tell it to treat the rare late orders as being as important as the common punctual ones. That improves the ranking of a rare class, and it pushes every score upwards, because the model is effectively trained on a world where lateness is far more common than it really is. The scores are no longer calibrated: they do not match observed frequencies.

    What still works is everything that depends only on the **order** of the scores: ranking orders by risk, choosing a threshold on validation, and measuring lift or PR AUC. The ranking is untouched by a monotonic shift.

    What breaks is any statement of the form "this order has a 0.8 chance of being late". That requires calibration, which is a separate step.

    **What earns the marks:** naming a plausible cause, distinguishing ranking from probability, and being explicit about which uses survive.

    **Common wrong turn:** saying the model is "overfitting" or "wrong". It is neither: it ranks well and is miscalibrated, which are different things.

### A5 · When the average is a lie <span class="week-badge">Week 04</span>

The Week 4 model caught 68% of late orders overall, 15% of late orders that stayed within one state, and 99% of those going to Rio de Janeiro.

Explain how a single model can produce such different numbers, and say what you would report to the team that will use it.

??? tip "Hint"
    What did the model learn to treat as risky?

??? success "A strong answer"
    The model's strongest features were distance and crossing a state border, so it learned that far means risky. That is true, and it means almost every long-distance late order gets flagged. It also means the model has learned nothing that identifies trouble close to home, so local late orders slip through.

    An overall recall of 68% is an average over two very different populations, and it describes neither.

    I would report the overall number together with the slices, each with the number of orders behind it, and state plainly in the model card that the warning system barely works for same-state orders, including São Paulo, the largest market in the data. Whoever relies on the model has to know who it fails.

    **What earns the marks:** linking the pattern to what the model learned, saying why the average hides it, and reporting slices with their counts rather than an overall figure alone.

    **Common wrong turn:** proposing to fix it by changing the threshold. A lower threshold flags more of everything; it does not give the model information it never had.

---

## Part B · Code reading { .section-label }

*Find what is wrong, and say what it costs. Fifteen points on the exam.*

### B1 · The join that grew <span class="week-badge">Week 02</span>

```python
orders = pd.read_csv("orders.csv")            # 96,204 rows, one per order
items = pd.read_csv("order_items.csv")        # one row per item in an order
payments = pd.read_csv("payments.csv")        # one row per payment

df = orders.merge(items, on="order_id").merge(payments, on="order_id")
print(len(df))                                 # 114,521
late_rate = df["is_late"].mean()
```

What has happened, what is wrong with `late_rate`, and how would you fix the code?

??? tip "Hint"
    What does one row of `df` represent now?

??? success "A strong answer"
    Items and payments are at a finer grain than orders: an order with three items and two payments becomes six rows. The join multiplies rows rather than adding columns, which is why 96,204 orders became 114,521 rows.

    `late_rate` is now a weighted average, in which large orders count several times. It is not the share of orders that are late, which is what the name claims.

    The fix is to bring every table to the order grain before joining: aggregate items to one row per order (count, total price, total freight, and the seller or category of the first item), do the same for payments, then join, and assert that the row count is unchanged afterwards.

    **What earns the marks:** identifying the grain mismatch, saying specifically how the statistic is distorted (large orders weighted more), and giving a fix that includes a check on the row count.

    **Common wrong turn:** suggesting `drop_duplicates()` on `order_id`. That keeps an arbitrary row and silently discards the other items, replacing a visible problem with an invisible one.

### B2 · The median that knew too much <span class="week-badge">Week 02</span> <span class="week-badge">Week 03</span>

```python
df["weight"] = df["weight"].fillna(df["weight"].median())
train, valid, test = split_by_time(df)
```

Explain what is wrong, and how much you would expect it to cost in practice.

??? tip "Hint"
    Could this value change if you split the data differently?

??? success "A strong answer"
    The median is computed over every row, including validation and test rows, so information from data the model should not have seen has entered the training features. It is a learned value, and learned values belong after the split, fitted on the training rows only, inside a pipeline so the same medians are applied everywhere.

    How much it costs depends on the statistic. A median over tens of thousands of rows barely moves when a few thousand unseen rows join it, so the score will be inflated by very little. The same mistake applied to a **per-group** statistic is far worse: in Week 3, a seller's late rate computed over all orders scored 1.89 on validation against 1.21 computed honestly, because each group is small enough that a few leaked rows dominate it.

    **What earns the marks:** naming the leak, placing the fix inside a pipeline fitted after the split, and distinguishing a leak that barely matters from one that destroys the result. An answer that says "data leakage" and stops earns one mark of three.

    **Common wrong turn:** proposing the mean instead of the median, or dropping the rows. Neither changes *when* the value is computed, which is the actual error.

### B3 · Fit, then transform, then fit again <span class="week-badge">Week 03</span>

```python
encoder = TargetEncoder(random_state=42)
X_train = encoder.fit_transform(train[["seller_id"]], train["is_late"])
X_valid = encoder.fit_transform(valid[["seller_id"]], valid["is_late"])

model = LogisticRegression().fit(X_train, train["is_late"])
score = average_precision_score(valid["is_late"], model.predict_proba(X_valid)[:, 1])
```

Two things are wrong here. Name both, and say which is worse.

??? tip "Hint"
    Look at the second line and the third line, and ask what each one learns.

??? success "A strong answer"
    **First**, `fit_transform` is called on the validation data. The encoder learns each seller's late rate *from the validation labels*, and those encodings are then used to score the validation set. The evaluation is meaningless: the answer has been used to build the feature it is judged with. Validation should only ever be `transform`ed with what was learned on training data.

    **Second**, the two encodings are not even on the same scale. Fitted separately, the same seller can receive different numbers in training and validation, so the model is applying weights learned for one encoding to another. Even without the leak, the score would be unreliable.

    The leak is worse: it makes the number dishonest rather than merely noisy. The fix for both is one line: put the encoder and the model in a `Pipeline`, fit it on training data, and call `predict_proba` on validation.

    **What earns the marks:** spotting both problems, explaining the leak in terms of the validation labels entering the features, and proposing the pipeline as the structural fix.

    **Common wrong turn:** stopping at "you should not call `fit_transform` twice" without saying what the consequence is.

### B4 · A feature from the future <span class="week-badge">Week 01</span> <span class="week-badge">Week 03</span>

A team predicts, at the moment a taxi passenger is picked up, how long their trip will take.

```python
features = ["trip_distance", "hour", "passenger_count", "fare_amount"]
model.fit(train[features], train["minutes"])
```

Their error drops from 5.2 to 4.5 minutes. Explain why that improvement is worthless, and give the general test that would have caught it.

??? tip "Hint"
    When is the fare known, and what is it charging for?

??? success "A strong answer"
    The fare does not exist at pickup. It is settled when the trip ends, and the meter charges by the minute whenever the taxi is slower than about 12 mph, so the fare partly *is* the duration being predicted. The model is reading the answer out of a column.

    The improvement is worthless because the feature will not exist when the model is used: a passenger at pickup has no fare yet. The model would fail on its first real trip.

    The general test is Week 1's: **for every feature, ask whether its value would be known at the moment of prediction.** Write the moment down in the problem card, then check each column against it. Here, every column settled at the end of the trip, the fare, the tip, the total and the fees, is forbidden.

    **What earns the marks:** explaining the mechanism by which the fare contains the duration, saying the feature will be unavailable in use, and stating the moment-of-prediction test in general terms.

    **Common wrong turn:** calling it overfitting. The model generalises perfectly well to data that includes fares; the problem is that such data will never exist at prediction time.

---

## Part C · Judgement { .section-label }

*Choose, and defend the choice. Ten points on the exam.*

### C1 · A rare and costly event <span class="week-badge">Week 01</span> <span class="week-badge">Week 04</span>

A hospital wants to flag patients likely to be readmitted within 30 days, so a nurse can call them. About 4% of patients are readmitted. A missed readmission is far costlier than an unnecessary phone call, and the team can call about 50 patients a week.

Choose a metric and a baseline, and say how you would set the threshold. Defend all three.

??? tip "Hint"
    What exactly does the hospital do with a prediction, and how many can it act on?

??? success "A strong answer"
    **Baseline:** always predict "no readmission", which is right 96% of the time and shows immediately that accuracy is useless here. A second rung with one rule a clinician would write, such as flagging patients with more than two previous admissions, sets a bar that any model must beat.

    **Metric:** since the positive class is rare and the hospital ranks patients rather than labelling them, PR AUC or lift is the right summary, with precision and recall reported at whatever threshold is chosen. Accuracy and ROC AUC both flatter a model on a 4% positive rate.

    **Threshold:** the capacity decides it. The team can call 50 patients a week, so the operating point is "the top 50 by score", and the number that matters is the precision within those 50: how many of the calls reach someone who really would have been readmitted. If instead the team could state the cost of a missed readmission against the cost of a call, I would choose the threshold that minimises total cost and check it against the break-even precision.

    **What earns the marks:** a baseline that exposes the class imbalance, a metric justified by the rarity *and* by how the output is used, and a threshold tied to a real constraint (capacity or costs) rather than 0.5.

    **Common wrong turn:** choosing F1 because the classes are imbalanced, without reference to what the hospital can actually do with the predictions.

### C2 · Which split? <span class="week-badge">Week 02</span>

A bank has five years of loan applications and wants a model to score **new applicants** at a branch network that is still expanding. Some customers appear several times; some branches opened only last year.

Choose a split and defend it. Say what each alternative would hide.

??? tip "Hint"
    Who, or when, will the model be used on?

??? success "A strong answer"
    The model will face future applications, from people and branches it has not seen. The strictest honest choice is a **time-based split**: train on the earlier years, validate on the next period, test on the most recent. That matches deployment, and it exposes drift such as changing credit conditions or newly opened branches.

    I would also **group by customer**, checking that no customer appears on both sides of the split. A repeat customer in both training and test lets the model recognise the person rather than learn what predicts repayment.

    A plain random split would hide both problems: it lets the model learn from the same months it is judged on, and it puts the same customers on both sides. The score would be the most flattering and the least useful.

    A grouped split alone, without time, would handle repeat customers but still let the model learn from the future.

    **What earns the marks:** choosing the split from how the model will be used, naming both risks (time and repeated entities), and saying what each rejected option conceals.

    **Common wrong turn:** stratifying by the target and stopping there. Stratification balances classes; it does nothing about time or repeated customers.

### C3 · Is the improvement real? <span class="week-badge">Week 04</span>

A colleague reports that their new model scores 1.95 on the test set, against 1.87 for the current one, and proposes replacing it.

What would you ask for before agreeing, and what result would convince you?

??? tip "Hint"
    How much would the score move if the test set had been a slightly different sample?

??? success "A strong answer"
    A single number says nothing about how much it would move on a different sample of the same kind of data. In Week 4, the 1.87 came with a 95% interval of 1.73 to 2.06, so 1.95 sits comfortably inside the range the current model already produces.

    I would ask for a bootstrap of the **difference**: resample the test set many times, compute both models on each resample, and look at the interval for the gap. Computing the two models on the same resamples matters, because it removes the variation that comes from the sample itself.

    I would be convinced if that interval stayed clear of zero. I would also ask what else changed: whether the new model was chosen after looking at this test set, in which case the comparison is no longer honest, and whether the improvement holds across the slices that matter.

    **What earns the marks:** rejecting the comparison on uncertainty grounds, asking for a paired interval on the difference rather than two separate intervals, and naming the test-set reuse risk.

    **Common wrong turn:** asking for a larger test set as the solution. More data narrows the interval but does not answer whether this difference is real.

### C4 · The decision that stopped paying <span class="week-badge">Week 04</span>

A warning system was tuned on a period when 11.8% of orders were late, assuming a missed late order costs ten times a false alarm. It cut the cost of mistakes by 43%. Deployed in a calmer period, with 4.4% of orders late, the same system cost *more* than warning nobody, even though the model ranked orders just as well.

Explain the mechanism, and say what you would change so that it does not happen again.

??? tip "Hint"
    What happens to precision when the positive class becomes rarer, at a fixed threshold?

??? success "A strong answer"
    At a fixed threshold, flagged orders are drawn from a population with far fewer late orders in it, so a smaller share of the flags are right: precision fell from about 22% to 7%. With a miss costing ten times a false alarm, a warning pays only when precision exceeds the break-even of 1/10, or 10%. Below that, every warning costs more than the misses it prevents.

    Nothing about the model changed. The world moved underneath a decision that had been fixed in place.

    What I would change: re-choose the threshold regularly on recent data, because the right threshold depends on the current positive rate; monitor the positive rate and the precision of the flags, so a shift is noticed in weeks rather than months; and, if the team has a fixed capacity, flag a fixed number of cases rather than everything above a fixed score. I would not re-tune on the test period after seeing it, since that would make the test score dishonest.

    **What earns the marks:** explaining the drop in precision through the change in prevalence, connecting it to break-even precision, and proposing monitoring or re-tuning rather than a better model.

    **Common wrong turn:** concluding that the model degraded or needs retraining on more data. Its ranking was unchanged; only the decision built on top of it failed.

---

## After this set { .section-label }

<div class="outcomes">
  <div class="outcome"><b>Count the questions where your answer named a mechanism</b>, not just a label. "Data leakage" is a label; "the validation labels entered the feature through the encoder" is a mechanism. The exam rewards the second.</div>
  <div class="outcome"><b>Go back to the week behind any question you found hard.</b> Each is tagged with its week, and every week page ends with its own <i>Check yourself</i> questions.</div>
  <div class="outcome"><b>Try them on your own project data.</b> Ask every question in Part C about your Project 1 question, and see whether your answers hold.</div>
</div>

**Next:** [Block 1 in review](../02-data-pipeline/review.md) · [the exam format](index.md)
