# Block 2 · Models & Optimization

<p class="block-sub">Weeks 5 to 8 · Hotel bookings</p>

Block 1 built something you can trust: a question with a precise target, data split the way the model will be used, features that cannot leak, and an evaluation that reports where the model fails. Project 1 proved you can do all of it yourself, on data nobody had prepared for you. What neither did is take the model seriously. Logistic regression and a single tree were tools borrowed to make a point about method.

This block opens them up. What is a model actually doing when it fits? How does it find its answer, and when does that search fail? What makes a model memorise instead of learn, and how do you stop it? And when a model tells you it is 80% sure, what is that worth?

<div class="roadmap-track">
  <div class="track-seg seg-1"><span class="track-weeks">Week 05</span><b>Fit</b><br>A shape, a loss, and coefficients you can read</div>
  <div class="track-seg seg-2"><span class="track-weeks">Week 06</span><b>Trees, forests & the gap</b><br>Memorising, and the two ways to stop it</div>
  <div class="track-seg seg-3"><span class="track-weeks">Week 07</span><b>Boost</b><br>Trees that fix each other, and the step size of a search</div>
  <div class="track-seg seg-4"><span class="track-weeks">Week 08</span><b>Choose</b><br>A ranking that holds, test once, honest confidence</div>
  <div class="track-seg seg-project"><span class="track-weeks">End of Week 8</span><b>Project 2</b><br>Brief to follow</div>
</div>

## Four promises a model makes { .section-label }

Block 1 was organised around four ways a score can lie. This block is organised around four promises every model makes, and the week that checks each one.

<div class="grid cards" markdown>

-   :material-function-variant:{ .lg .middle } **"I found the pattern"**

    ---

    A model is a shape plus a loss: a rule for what counts as a mistake, and a search for the parameters that make mistakes smallest. Once you can read a coefficient, a linear model stops being a black box.

    **Checked in Week 05**

-   :material-mirror:{ .lg .middle } **"I did not just memorise"**

    ---

    Any model complex enough can reproduce its training data perfectly and be useless. The gap between the two scores is measurable, and there are two ways to close it: limit the model, or average many.

    **Checked in Week 06**

-   :material-stairs-down:{ .lg .middle } **"I will find it reliably"**

    ---

    Fitting is a search, and searches fail. Boosting makes the step size yours to choose: too large and it overshoots, too small and it never arrives. Both are visible on one curve, and both are fixable.

    **Checked in Week 07**

-   :material-scale-balance:{ .lg .middle } **"My confidence is honest"**

    ---

    A score of 0.8 should mean something. Checking that a ranking holds beyond one period, choosing for a stated reason, and making probabilities mean what they say are the last steps before anyone can rely on the output.

    **Checked in Week 08**

</div>

## A bench and a field { .section-label }

Block 1 taught on Olist and set Project 1 on New York taxis. Neither comes with us. A model block needs data chosen for what it shows about **models**, and taxi fares are nearly a formula — perfect for reading a coefficient, useless for watching a model overfit.

From here the running example is **hotel bookings**: 119,390 reservations at two Portuguese hotels, arrivals from July 2015 to August 2017. The data half is already done, in the open, on [the dataset page](dataset.md) and the notebook beside it. Every lab from Week 5 starts with the same two lines and the same table.

Each week then works at two levels, and the labs say which one they are on.

<div class="outcomes">
  <div class="outcome"><b>The bench.</b> Small, clean, often made up on purpose. You turn one knob and watch one thing move. Nothing is hidden, and nothing is realistic.</div>
  <div class="outcome"><b>The field.</b> The hotel data, with the split by booking date, a baseline beside every score, and the mess left in. Everything Block 1 taught still applies here, unchanged.</div>
</div>

The bench is where a mechanism becomes visible. The field is where you find out how much of it survives contact with real columns. Most weeks you will be surprised by how much smaller the effect is in the second place than the first — that gap is the lesson, not a disappointment.

## Two tracks, one table { .section-label }

The class splits in two. Both halves work the same rows, the same split and the same pipeline, and predict a different column.

| | The question | Target | What a model must beat |
|---|---|---|---|
| **A** | What will this booking pay per night? | `adr`, in euros | predicting the mean: **€29.92** average error |
| **B** | Will this booking be cancelled? | `is_canceled`, 0 or 1 | guessing: **lift 1.00**, at a 38.6% base rate |

They are not two halves of one lesson. They disagree, and the disagreement is the point:

- **Cancellation** has the dramatic failures. Two leaked columns, one of which gives three perfect scores, and a base rate that moves between periods so a raw score cannot be compared across them.
- **The nightly rate** has the clearest model gap. A straight line reaches R² 0.42; boosting reaches 0.74 without being told anything new.

Neither group sees the whole picture alone, so Weeks 7 and 8 put you back together and you compare findings.

!!! note "Why not everybody does both"
    Because doing one properly is worth more than doing two approximately, and because having someone in the room who got a different answer is the cheapest way to learn that the answer depends on the question.

## The bar to beat { .section-label }

Both tracks start from a model you can read end to end, fitted in Week 5. Everything after that is measured against it, on the same validation period.

| | Floor | Week 5 | What later weeks have to clear |
|---|---|---|---|
| **A · the nightly rate** | €29.92 average error | **€21.31**, R² 0.421 | a lower error, with an interval that clears this one |
| **B · cancellation** | lift 1.00 | **lift 1.99**, PR AUC 0.795 | a higher lift, on the same period |

!!! note "What counts as progress"
    Not a better number on its own. A better number **on the same validation period**, with an interval that clears the old one, from a model whose extra complexity you can justify. Week 8 makes that standard precise.

## Week by week { .section-label }

<div class="block-card" markdown>

<div class="block-head">
  <span class="block-num">2</span>
  <span class="block-label">Models & Optimization</span>
  <span class="block-weeks">Weeks 5 to 8</span>
</div>

<p class="block-sub">From "it fits" to "I can defend why this model and not that one".</p>

<div class="week-row">
  <div class="week-num">05</div>
  <div class="week-body"><b>Fit.</b> A model is a shape and a rule for being wrong. The nightly rate read as a starting price and a price per guest; cancellation read as odds. Two models, one idea, and the only week where you can see all the way through.</div>
</div>

<div class="week-row">
  <div class="week-num">06</div>
  <div class="week-body"><b>Trees, forests & the gap.</b> Why a deeper tree stops helping, and how far the training and validation scores drift apart. Two ways to close the gap: limit the model, or average hundreds of trees that disagree. Which columns a forest really uses, measured honestly.</div>
</div>

<div class="week-row">
  <div class="week-num">07</div>
  <div class="week-body"><b>Boost.</b> Trees that fix each other's mistakes, one at a time. The learning rate as the step size of a search, with too big, too small and early stopping on one curve. <code>HistGradientBoosting</code> against XGBoost on an equal budget, and what the extra score costs.</div>
</div>

<div class="week-row">
  <div class="week-num">08</div>
  <div class="week-body"><b>Choose.</b> Validation on several later periods, to see whether a ranking holds. One model, chosen for a reason. The test set, opened once. Probabilities checked against what happened, and a five-line model card.</div>
</div>

<div class="block-project" markdown>
**Project 2.** Starts at the end of Week 8. The brief will be published then.
</div>

</div>

## What you build { .section-label }

<div class="outcomes">
  <div class="outcome"><b>A linear model you can read line by line</b>, in euros or in odds, and the floor it has to beat.</div>
  <div class="outcome"><b>A depth sweep and a random forest</b>, with the gap between training and validation measured rather than guessed.</div>
  <div class="outcome"><b>A boosted model in two libraries</b>, each given the same tuning budget, and an honest account of what it bought over the readable model.</div>
  <div class="outcome"><b>One model, chosen for a stated reason</b>, checked on several periods, tested once, and described in a five-line model card.</div>
</div>

## Before you start { .section-label }

<div class="principle" markdown>

**Everything in Block 1 still applies.**

The split is still by time, learned steps still live inside a pipeline, and test is still looked at once. A better model does not buy you a looser method: it makes a loose method more dangerous, because the score is now impressive enough to believe.

</div>

Worth rereading: [Block 1 in review](../02-data-pipeline/review.md), and your own Project 1 repository — not for its data, which we are leaving behind, but for the decisions you made in it and the reasons you wrote down.

**Next:** [The dataset](dataset.md), then [Week 05 · Fit](week-05-linear-models.md)
