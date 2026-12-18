# Week 08 · Choose

!!! abstract "At a glance"
    **Block:** 2 · Models & Optimization
    **The promise checked:** *"My confidence is honest."*
    **Before class:** [Choosing a metric](../06-reference/metrics.md), and figures 3 and 12 of the [visual tour](https://github.com/evisp/ml-course-labs/blob/main/block-2-data/visual-tour.ipynb), about fifteen minutes
    **In class:** your group's choose notebook
    **After this week:** Project 2 starts

## The notebooks

<div class="grid cards" markdown>

-   :material-currency-eur:{ .lg .middle } **Group A** · the nightly rate

    ---

    Check whether your ranking holds, choose one model, open the test set, and write its card.

    [:octicons-arrow-right-24: `block-2-models/rate-choose-lab.ipynb`](https://github.com/evisp/ml-course-labs/blob/main/block-2-models/rate-choose-lab.ipynb)

-   :material-calendar-remove-outline:{ .lg .middle } **Group B** · cancellation

    ---

    Check whether your ranking holds, choose one model, open the test set, check its probabilities, and write its card.

    [:octicons-arrow-right-24: `block-2-models/cancel-choose-lab.ipynb`](https://github.com/evisp/ml-course-labs/blob/main/block-2-models/cancel-choose-lab.ipynb)

</div>

## Why this matters

> Every number so far came from one validation period. Before you trust a ranking, ask whether it would survive another one.

For three weeks you have compared models on the same three months of bookings. That made the comparisons fair, but it also means every decision rests on one period's opinion. A model that won by a small margin there may simply have been lucky with those three months.

This week you check that, choose one model with a reason you could defend, and then do the one thing the block has saved for the end: **look at the test set, once**. Then you ask whether the model's confidence means what it says, and write down, in five lines, what it is for and where it should not be used.

## This week at a glance

```mermaid
flowchart LR
    A["<b>More than one opinion</b><br/>several validation windows · §1"] --> B["<b>Choose, with a reason</b><br/>score, stability, readability, cost · §2"]
    B --> C["<b>Open the test set</b><br/>once · §3"]
    C --> D["<b>Is the confidence honest?</b><br/>probabilities, and errors for whom · §4"]
    D --> E["<b>The model card</b><br/>five lines · §5"]
```

## Learning outcomes

By the end of this week you can:

- validate on several consecutive periods instead of one, and say whether a ranking holds up
- choose a model with a stated reason that goes beyond the top score
- explain what the test set is for, and why it is looked at only once
- check whether predicted probabilities match how often things actually happen
- write a short model card that someone else could act on

## 1. More than one opinion { .section-label }

Instead of one validation period, use several, each one later than the last. Train on everything before a cut-off, validate on the months after it, move the cut-off forward, and repeat. This is cross-validation for data with time in it. It never lets a model learn from bookings made after the ones it is judged on.

You get a score per window, not one score. Look at two things: how much each model's score moves from window to window, and whether the order of the models stays the same. A lead that holds in every window is real. A lead that flips is noise.

## 2. Choose, with a reason { .section-label }

The highest average score is one reason. It is rarely the only one. Before you choose, put four things side by side:

| | Ask |
|---|---|
| **Score** | how much better than the floor, and than the next model? |
| **Stability** | does that lead hold across the windows in § 1? |
| **Readability** | could you explain one prediction to the person who will act on it? |
| **Cost** | how long does it take to fit, and to refit every month? |

Then write your choice in one sentence that names the trade-off you accepted, for example: *the forest, because its lead held in every window and nobody needs to read its predictions one by one.*

## 3. Open the test set, once { .section-label }

The test set is the bookings made in 2017, untouched since Week 05. It exists to answer one question: **does the model you chose still work on bookings it was never tuned for?** It does that only once. If you look, change something and look again, test has become a second validation set and can no longer tell you anything new.

Two things will be different there, and the visual tour shows why. Test bookings are made closer to arrival (figure 3), and fewer of them are cancelled (figure 12). So the raw score can move even if the model did nothing wrong. Compare against the floor *on test*, and, for cancellation, read lift as well as PR AUC.

If the test score is clearly worse than validation, write that down. It is a finding, not a failure, and it is far better found now than by the hotel.

## 4. Is the confidence honest? { .section-label }

**Group B.** A model that says *0.8* should be right about 80% of the time it says so. Group the test bookings by predicted probability, then compare each group's average prediction with how often those bookings were actually cancelled. If the bookings scored around 0.8 were cancelled only 60% of the time, the model is overconfident, and anyone using its numbers as probabilities will be misled.

**Group A.** A rate model gives no probability, but the same question applies: is the error the same for everyone? Split the test errors by hotel, by segment and by price range. An average miss of a few euros can hide one group the model serves badly.

## 5. The model card { .section-label }

Five lines, written for someone who did not build the model:

1. **What it predicts**, and at what moment.
2. **What it learned from**: which bookings, and which period.
3. **How good it is on test**, next to the floor.
4. **Where it is weak**: the group or situation it serves worst.
5. **What not to use it for.**

If you cannot fill one of the lines, that is the most useful thing the card tells you.

## In the notebook

| Section | What to look for |
|---|---|
| Several windows | each model's score per window, and whether the ranking changes |
| Choose | your choice, and the trade-off it accepts, in one sentence |
| Test, once | the test score next to the test floor, and how it compares with validation |
| Honest confidence | Group B: predicted against actual, by probability band. Group A: errors by group |
| Model card | five lines, each one answered |

## Summary

- One validation period is one opinion. Validate on several later periods and check whether the ranking holds.
- Choose a model for a stated reason: score, stability, readability and cost, not the top number alone.
- The test set answers one question, once: does the chosen model work on data it was never tuned for?
- A probability should mean what it says. Check it. For a rate model, check who the errors fall on.
- A model card is five lines anyone can act on, and the line you cannot fill is the one that matters most.

**Next:** Block 2 is done. Project 2 starts at the end of this week; its brief will be published then.

## Resources

- [Choosing a metric](../06-reference/metrics.md)
- [scikit-learn: cross-validation for time series](https://scikit-learn.org/stable/modules/cross_validation.html#time-series-split)
- [scikit-learn: probability calibration](https://scikit-learn.org/stable/modules/calibration.html)
- [Model Cards for Model Reporting](https://arxiv.org/abs/1810.03993), the paper that named the idea
