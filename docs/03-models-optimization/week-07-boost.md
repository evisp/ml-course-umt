# Week 07 · Boost

!!! abstract "At a glance"
    **Block:** 2 · Models & Optimization
    **The promise checked:** *"I will find it reliably."*
    **Before class:** [How tree-based models work § 3](tree-models.md#3-gradient-boosting), including *Other boosting libraries*, about twenty minutes
    **In class:** your group's boosting notebook

## The notebooks

This week's notebooks use XGBoost, which does not come with scikit-learn. Install it once in your course environment:

```bash
conda activate ml-course
conda install -c conda-forge xgboost
```

<div class="grid cards" markdown>

-   :material-currency-eur:{ .lg .middle } **Group A** · the nightly rate

    ---

    Your three models from last week, two boosting libraries, and one scoreboard for all five.

    [:octicons-arrow-right-24: `block-2-models/rate-boost-lab.ipynb`](https://github.com/evisp/ml-course-labs/blob/main/block-2-models/rate-boost-lab.ipynb)

-   :material-calendar-remove-outline:{ .lg .middle } **Group B** · cancellation

    ---

    Your three models from last week, two boosting libraries, and one scoreboard for all five.

    [:octicons-arrow-right-24: `block-2-models/cancel-boost-lab.ipynb`](https://github.com/evisp/ml-course-labs/blob/main/block-2-models/cancel-boost-lab.ipynb)

</div>

## Why this matters

> A forest asks many trees the same question and averages the answers. Boosting asks one tree at a time to fix what the others got wrong.

A random forest grows its trees independently and lets their mistakes cancel. Boosting does the opposite: each new tree is fitted to what the trees before it got wrong, and only part of its answer is kept. Hundreds of weak trees, each correcting the last, usually end up beating a forest.

Boosting also brings back an idea from Week 05: **fitting is a search**. Every round takes a step towards a better model, and the size of the step is yours to choose. Too big and the search overshoots; too small and it runs out of rounds before it arrives. This week you watch both happen, then let the model find the right moment to stop.

## This week at a glance

```mermaid
flowchart LR
    A["<b>Fix what is left</b><br/>each tree fits the errors · §1"] --> B["<b>A search with a step size</b><br/>learning rate and rounds · §2"]
    B --> C["<b>Stop at the right time</b><br/>early stopping · §2"]
    C --> D["<b>Two libraries</b><br/>HistGradientBoosting, XGBoost · §3"]
    D --> E["<b>A fair contest</b><br/>the same tuning budget · §3"]
    E --> F["<b>Five models, one table</b><br/>score, time, readability · §4"]
```

## Learning outcomes

By the end of this week you can:

- explain boosting as small trees added in sequence, each fitted to what is left
- read a validation curve over boosting rounds, and say whether a learning rate is too high, too low or about right
- use early stopping, and say what it is protecting you from
- fit the same model with two boosting libraries, and compare them on equal terms
- put a boosted model on a scoreboard next to simpler models and say what the extra score costs

## 1. Fix what is left { .section-label }

Start with the simplest guess: the average. Measure how far off it is for every booking. Fit a small tree to those misses, not to the original target, and add **part** of its answer to the guess. Measure the misses again, fit another small tree, add part of it, and repeat.

![Four rounds of gradient boosting on five bookings, with the misses shrinking each round](../assets/images/03-models-optimization/ref-boosting-rounds-light.svg#only-light)
![Four rounds of gradient boosting on five bookings, with the misses shrinking each round](../assets/images/03-models-optimization/ref-boosting-rounds-dark.svg#only-dark)

Each tree on its own is nearly useless. In sequence, they drive the misses down round after round. The worked example behind this picture is in [How tree-based models work § 3](tree-models.md#3-gradient-boosting).

## 2. A search with a step size { .section-label }

"Part of its answer" is the **learning rate**. It is the step size of the search, and it trades against the number of rounds:

- **Too high**, and each tree overcorrects. Validation improves fast for a few rounds, then gets worse as the model starts chasing noise.
- **Too low**, and every step is tiny. Validation is still improving when you run out of rounds.
- **About right**, and validation improves steadily, levels off, and stays level.

Halving the learning rate roughly doubles the rounds you need, so the two are tuned together, never separately.

**Early stopping** watches the validation score as the rounds go by and stops when it has not improved for a while. It answers the question "how many rounds?" for you, as long as the validation rows it watches are ones you are allowed to look at. `HistGradientBoosting` takes a random slice of the training rows for this. XGBoost lets you pass in your own validation period, which keeps the split by booking date intact.

**In the notebook:** the same model at three learning rates, round by round. Name which curve is which before you read the labels.

## 3. Two libraries, one contest { .section-label }

**`HistGradientBoosting`** comes with scikit-learn. **XGBoost** is a separate library and the one you will meet most often in industry. The idea is the same in both; they differ in how each tree is grown and in the penalties built in to stop it overfitting. The differences, and which knob in one matches which in the other, are in [How tree-based models work § 3](tree-models.md#other-boosting-libraries).

Comparing two libraries is only fair under three conditions:

1. **The same features**, the same split, the same validation period.
2. **The same tuning budget.** Each library gets the same number of settings to try. Otherwise the winner is just whichever one you spent longer on.
3. **The same metric**, decided before you look at the results.

**In the notebook:** each library gets the same small set of settings. Then you compare the best of each.

## 4. What did boosting buy? { .section-label }

The notebook ends with all five models on one scoreboard: the linear model, the best tree and the forest from last week, and the best of each boosting library. It now has two new columns: **how long each took to fit**, and **whether you can explain a single prediction to someone**.

A better score is not automatically a better model. The linear model from Week 05 can be read line by line, in euros or in odds. A boosted model with hundreds of trees cannot. Decide what the extra score is worth before you hand anyone the harder model.

## In the notebook

| Section | What to look for |
|---|---|
| The scoreboard so far | last week's three models, refitted, so everything is compared on equal terms |
| `HistGradientBoosting` | its score with the defaults, before you change anything |
| The step size | three learning rates, round by round; then early stopping on the same model |
| XGBoost | the same model in another library, with the same treatment |
| A fair contest | the best of each library, each given the same budget |
| The full scoreboard | score, fit time and readability, side by side |
| Where the gain comes from | which bookings boosting improves most over the linear model |

## Summary

- Boosting adds small trees one at a time. Each one is fitted to what the trees before it got wrong.
- The **learning rate** is the step size of the search. Too high overshoots, too low never arrives, and it trades against the number of rounds.
- **Early stopping** chooses the number of rounds for you. Make sure it watches rows you are allowed to look at.
- Different libraries implement the same idea differently. Compare them only with the same features, the same budget and the same metric.
- Put the extra score next to what it costs in time and in readability before deciding it was worth it.

**Next:** [Week 08 · Choose](week-08-choose.md): one model, a reason for it, and the test set, opened once.

## Resources

- [How tree-based models work § 3](tree-models.md#3-gradient-boosting), and its subsection on other boosting libraries
- [scikit-learn: HistGradientBoosting](https://scikit-learn.org/stable/modules/ensemble.html#histogram-based-gradient-boosting)
- [XGBoost documentation](https://xgboost.readthedocs.io/)
- [Week 05 § 2 · Fitting is a search](week-05-linear-models.md#2-fitting-is-a-search): the same idea, on two numbers
