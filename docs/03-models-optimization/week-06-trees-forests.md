# Week 06 · Trees, forests & the gap

!!! abstract "At a glance"
    **Block:** 2 · Models & Optimization
    **The promise checked:** *"I did not just memorise."*
    **Before class:** [How tree-based models work](tree-models.md), sections 1 and 2, about twenty minutes
    **In class:** sections 5 to 8 of your group's lab, the same notebook as last week

## The notebooks

Same labs as Week 05: carry on from section 5. If you skipped the visual tour, its figures 9, 10 and 13 are the ones this week leans on.

<div class="grid cards" markdown>

-   :material-currency-eur:{ .lg .middle } **Group A** · the nightly rate

    ---

    Sections 5 to 8: the depth sweep, the forest, which columns it uses, and where it misses.

    [:octicons-arrow-right-24: `block-2-models/rate-lab.ipynb`](https://github.com/evisp/ml-course-labs/blob/main/block-2-models/rate-lab.ipynb)

-   :material-calendar-remove-outline:{ .lg .middle } **Group B** · cancellation

    ---

    Sections 5 to 8: the depth sweep, the forest, which columns it uses, and where it is weak.

    [:octicons-arrow-right-24: `block-2-models/cancel-lab.ipynb`](https://github.com/evisp/ml-course-labs/blob/main/block-2-models/cancel-lab.ipynb)

</div>

Also there: the [visual tour](https://github.com/evisp/ml-course-labs/blob/main/block-2-data/visual-tour.ipynb) and the [data notebook](https://github.com/evisp/ml-course-labs/blob/main/block-2-data/notebook.ipynb).

## Why this matters

> A model that is perfect on the rows it has seen has told you nothing yet.

Last week's linear model could be read line by line, but it could not bend. One number for "August" had to serve both hotels, and the only way round that was to build `hotel_month` by hand.

A tree bends without being told. It asks a question, splits the bookings in two, and keeps going. The trouble is that it does not know when to stop. Left alone, it keeps splitting until every booking sits in a group of its own, gets every one of them right, and has learned nothing it can use on the next booking.

This week is about measuring that, the **gap** between how a model does on the rows it was fitted on and how it does on rows it has not seen, and about the two ways of closing it: **limit** the model, or **average** many of them.

## This week at a glance

```mermaid
flowchart LR
    A["<b>One tree</b><br/>questions, split by split · §1"] --> B["<b>Too deep</b><br/>perfect on train · §2"]
    B --> C["<b>The gap</b><br/>train against validation · §2"]
    C --> D["<b>Limit it</b><br/>depth for trees,<br/>ridge and lasso for lines · §3"]
    C --> E["<b>Average it</b><br/>a random forest · §3"]
    D --> F["<b>Read it honestly</b><br/>which columns, and how sure · §5"]
    E --> F
```

## Learning outcomes

By the end of this week you can:

- explain a decision tree as a set of questions, and as straight cuts through the data
- read a train-against-validation curve and point at where a model starts memorising
- close the gap two ways, by limiting a model and by averaging many, and say which a random forest does
- explain why hiding columns from each tree makes a forest better
- tell built-in importance from permutation importance, and say which one to report

## 1. A tree is a set of questions { .section-label }

Every split is one question about one column: *was it booked more than 100 days ahead?* Each answer sends the booking left or right, and the next question depends on which way it went. The same tree can be drawn as a diagram of questions or as straight cuts through the data, and the two pictures say the same thing.

![A two-level decision tree shown as questions, and as straight cuts through ten bookings](../assets/images/03-models-optimization/ref-tree-cuts-light.svg#only-light)
![A two-level decision tree shown as questions, and as straight cuts through ten bookings](../assets/images/03-models-optimization/ref-tree-cuts-dark.svg#only-dark)

How the tree picks each question, worked by hand on ten bookings, is in [How tree-based models work § 1](tree-models.md#1-decision-tree). In the lab, section 5 prints a depth-3 tree from your own data, and `codes()` turns its category codes back into words.

## 2. The gap { .section-label }

Fit the same tree at depth 2, 4, 6 and so on, up to no limit, and keep two scores for each: one on the rows it was fitted on, one on validation. The first keeps improving the deeper you go. The second improves, levels off, then gets worse. The distance between the two lines is the gap, and the point where validation turns is where the tree stops learning prices or cancellations and starts learning individual bookings.

![The same points fitted by trees of depth 2, depth 5 and no limit](../assets/images/03-models-optimization/ref-tree-overfit-light.svg#only-light)
![The same points fitted by trees of depth 2, depth 5 and no limit](../assets/images/03-models-optimization/ref-tree-overfit-dark.svg#only-dark)

**In the lab, section 5:** find the depth where your validation score is best, and compare the unlimited tree with it. Then compare the unlimited tree with the depth-2 tree. You may be surprised which one does better on validation.

## 3. Two ways to close it { .section-label }

**Limit the model.** For a tree, that means a maximum depth or a minimum number of bookings in each leaf. For a linear model, it means a penalty that pulls the coefficients towards zero: ridge shrinks them all, lasso sets some to exactly zero. Both trade a little accuracy on training rows for a model that holds up on new ones.

![As the penalty grows, ridge shrinks every coefficient towards zero while lasso sets them to zero one at a time](../assets/images/03-models-optimization/ref-regularisation-paths-light.svg#only-light)
![As the penalty grows, ridge shrinks every coefficient towards zero while lasso sets them to zero one at a time](../assets/images/03-models-optimization/ref-regularisation-paths-dark.svg#only-dark)

**Average many models.** A random forest grows hundreds of deep trees, each on its own random sample of the bookings, and averages them. Each tree is jagged in its own place, and the jags cancel. Averaging only works if the trees disagree, so at every split each tree is shown only some of the columns. That share is `max_features`.

![Two jagged single trees, each fitted on its own sample, and the smooth average of three hundred](../assets/images/03-models-optimization/ref-forest-average-light.svg#only-light)
![Two jagged single trees, each fitted on its own sample, and the smooth average of three hundred](../assets/images/03-models-optimization/ref-forest-average-dark.svg#only-dark)

**In the lab, section 6:** three forests that differ only in `max_features`. Check whether showing each split every column (`1.0`) really does worse than hiding some.

Ridge and lasso are not in the lab; [How linear models work § 3](linear-models.md#3-ridge-lasso-and-regularisation) shows them on the hotel data, including the travel-agent codes they pull back hardest.

## 4. More data closes it too { .section-label }

A model memorises more easily when there is less to learn from. You can see this without writing new code: set `SAMPLE = 20_000` in the first cell of your lab, run it again, and put the two scoreboards side by side.

Look at the forest's lead over the linear model on the full data and on the sample. Which way does it move, and why would a flexible model gain more from extra rows than a straight line does?

## 5. Which column did it use? { .section-label }

A forest reports `feature_importances_` for free, and it is the number most people quote. It counts how much each column helped *while fitting*, so it favours columns with many possible split points, and columns whose pattern held in training but has since faded.

Permutation importance asks a fairer question: shuffle one column on validation, and how much worse does the model get? Report that one. The two methods, and where each misleads, are in [How tree-based models work § 5](tree-models.md#5-how-to-read-a-tree-model).

**In the lab, section 6:** find the column whose two ranks are furthest apart. The two groups get different answers, for different reasons, and both are worth hearing in class.

## In the lab

| Section | What to look for |
|---|---|
| 5 · A decision tree | where validation turns while training keeps improving; one path through the depth-3 tree, read aloud |
| 6 · A random forest | whether hiding columns helps; the column with the biggest gap between its two importance ranks |
| 7 · The scoreboard | the gap column: which model memorises most, and whether that makes it the worst |
| 8 · Where it misses | the group the best model serves worst, and whether that group is large or small |
| 10 · Stretch | which model needed the features you were given, and which barely noticed |

## Summary

- A tree splits the data with one question at a time. Left alone, it keeps splitting until it has memorised the training rows.
- The **gap** between the training score and the validation score is how memorising shows up. Measure it; don't guess it.
- There are two ways to close the gap: **limit** the model (depth for trees, ridge or lasso for lines) or **average** many models (a forest). More data helps too.
- A forest works because its trees disagree, and hiding columns from each split is what makes them disagree.
- Report permutation importance on validation, not the built-in number.

**Next:** [Week 07 · Boost](week-07-boost.md): trees that fix each other's mistakes, one after another.

## Resources

- [How tree-based models work](tree-models.md): sections 1, 2 and 5 for this week
- [How linear models work § 3](linear-models.md#3-ridge-lasso-and-regularisation): ridge and lasso
- [scikit-learn: decision trees](https://scikit-learn.org/stable/modules/tree.html) and [random forests](https://scikit-learn.org/stable/modules/ensemble.html#forest)
- [Permutation importance](https://scikit-learn.org/stable/modules/permutation_importance.html)
