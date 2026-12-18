# Block 2 · Cases

<p class="block-sub">Ten cases on reading models, overfitting, trees and forests, boosting, and choosing a model.</p>

Each case gives you a situation and asks three things about it: what the idea is (**Recall**, 2 points), what the numbers show (**Analyse**, 3 points), and what you would do (**Transfer**, 3 points). That is the shape of every exam question. None of the cases uses a course dataset; the ideas are the same everywhere.

!!! tip "How to use this"
    Write all three steps **before** you open anything. Use the formulas given with each case; you do not need to know them by heart. Then read the answer, and pay most attention to *what earns the marks*.

<span class="level-badge level-recall">Recall · 2</span> <span class="level-badge level-analyse">Analyse · 3</span> <span class="level-badge level-transfer">Transfer · 3</span> · the [formula sheet](formulas.md) has everything on one page.

---

## Fitting and reading a model { .section-label }

### Case 1 · What a coefficient says <span class="week-badge">Week 05</span> { data-toc-label="Case 1 · What a coefficient says" }

A linear regression predicts monthly apartment rent in euros. The numeric features were standardised before fitting; the city was one-hot encoded with **Durrës** as the dropped reference.

| Term | Coefficient | Feature mean | Feature standard deviation |
|---|:--:|:--:|:--:|
| Intercept | 420 | | |
| Area (m²) | +95 | 75 | 25 |
| Age of building (years) | −20 | 30 | 15 |
| Floor | +8 | 3 | 2 |
| City = Tirana | +130 | | |
| City = Vlorë | +60 | | |

!!! abstract "Formulas you can use"
    \( z = \frac{x - \text{mean}}{\text{sd}} \) · \( \hat y = b + w_1 z_1 + w_2 z_2 + \dots \) · Effect of one original unit \( = \frac{w}{\text{sd}} \)

<p class="step"><span class="level-badge level-recall">a · Recall · 2</span> What does the intercept of 420 mean here? What does the area coefficient of +95 mean?</p>

<p class="step"><span class="level-badge level-analyse">b · Analyse · 3</span> Predict the rent of a 100 m² apartment in a 15-year-old building, on floor 5, in Tirana. How many euros does one extra square metre add? One extra floor?</p>

<p class="step"><span class="level-badge level-transfer">c · Transfer · 3</span> Respond to three claims: "Area matters twelve times more than floor." "Moving an apartment to Tirana would raise its rent by €130." "We can use the model in Shkodër too." For the last one, say what the model will actually do.</p>

??? tip "Hint"
    Every coefficient is "per standard deviation", and every city is compared with the one that was dropped.

??? success "A strong answer"
    **a.** The intercept is the predicted rent of an apartment in Durrës whose area, age and floor are all at their averages (75 m², 30 years, floor 3): €420. The +95 means that, with everything else fixed, an apartment one standard deviation larger (25 m² more) is predicted to rent for €95 more.

    **b.** \(z_{\text{area}} = (100 - 75)/25 = 1\), \(z_{\text{age}} = (15 - 30)/15 = -1\), \(z_{\text{floor}} = (5 - 3)/2 = 1\). Rent \(= 420 + 95(1) - 20(-1) + 8(1) + 130 = €673\). One square metre adds \(95 / 25 = €3.80\); one floor adds \(8 / 2 = €4\).

    **c.** *Twelve times:* true per typical difference (one standard deviation), which is the fair way to compare them; false per unit, where one floor (€4) is worth about the same as one square metre (€3.80). Say which comparison you mean. *Moving to Tirana:* the €130 is a difference between apartments in Tirana and similar ones in Durrës in this data, not the effect of moving one; the model has learned an association, not a cause. *Shkodër:* the model has no column for it, so all city columns are 0 and every Shkodër apartment is priced as if it were in Durrës. I would not use it there without data from Shkodër, or at least I would say plainly that it is priced as Durrës.

    **What earns the marks.** a (2): the intercept tied to the reference city and average features, and "per standard deviation, other things fixed". b (3): €673 with the working, €3.80 and €4. c (3): the per-sd/per-unit distinction, association not cause, and what happens to an unseen city.

    **Common wrong turn.** Reading the intercept as "the base rent of any apartment". It is the rent of one specific, average apartment in the reference city.

### Case 2 · From a score to a probability <span class="week-badge">Week 05</span> <span class="week-badge">Week 08</span> { data-toc-label="Case 2 · From a score to a probability" }

A logistic regression predicts whether a subscriber will cancel in the next month. Features are not scaled.

| Term | Coefficient |
|---|:--:|
| Intercept | −2.0 |
| Support calls last month | +0.4 per call |
| Month-to-month contract (1 = yes) | +1.1 |
| Years as a customer | −0.3 per year |

The model was fitted with balanced class weights. About 12% of subscribers cancel in a month, but the model's average predicted probability is 0.38.

!!! abstract "Formulas you can use"
    \( s = b + w_1 x_1 + \dots \) · \( p = \frac{1}{1 + e^{-s}} \) · Odds \( = \frac{p}{1-p} \) · Odds multiplier \( = e^{w} \) · \( e^{0.4} \approx 1.49 \), \( e^{0.3} \approx 1.35 \), \( e^{-0.1} \approx 0.90 \)

<p class="step"><span class="level-badge level-recall">a · Recall · 2</span> What is the difference between a probability and odds? What does a positive coefficient mean in a logistic regression?</p>

<p class="step"><span class="level-badge level-analyse">b · Analyse · 3</span> A subscriber has made 3 support calls, is on a month-to-month contract, and has been a customer for 2 years. Calculate the score and the probability. By how much do the odds change with one more call, and what is the probability then?</p>

<p class="step"><span class="level-badge level-transfer">c · Transfer · 3</span> The retention team wants to offer a discount to everyone with a probability above 0.5. Should they? What would you do instead?</p>

??? tip "Hint"
    Compare 0.38 with 12%. What did balanced class weights ask the model to pretend?

??? success "A strong answer"
    **a.** A probability is a share between 0 and 1; odds are the probability of the event against the probability of no event, "how many to one". A positive coefficient means a higher value of that feature raises the log-odds, and so the probability, with the other features fixed.

    **b.** \(s = -2.0 + 0.4(3) + 1.1(1) - 0.3(2) = -0.3\). \(p = 1 / (1 + e^{0.3}) \approx 1 / 2.35 \approx 0.43\). One more call multiplies the odds by \(e^{0.4} \approx 1.49\): the score becomes \(0.1\), and \(p = 1/(1 + e^{-0.1}) \approx 1/1.90 \approx 0.52\). (Check: odds go from \(0.43/0.57 \approx 0.74\) to \(0.74 \times 1.49 \approx 1.11\).)

    **c.** No, not with 0.5 on these scores. The model was trained as if cancellers were as common as stayers, so its probabilities are pushed up: it predicts 0.38 on average while only 12% cancel. A threshold of 0.5 on such scores does not mean "more likely than not". The ranking is still useful. I would either give the discount to as many top-ranked subscribers as the budget allows, or calibrate the scores on validation data (so that among customers scored 0.3, about 30% really cancel) before using a probability threshold, and check calibration with a table of predicted against observed rates.

    **What earns the marks.** a (2): probability against odds, and the direction of a positive coefficient. b (3): −0.3 and 0.43, the ×1.49 multiplier, and about 0.52. c (3): the scores are not calibrated (with the 0.38 against 12% evidence), ranking still works, and a concrete alternative (budget-based top-\(k\) or calibration).

    **Common wrong turn.** "Each call adds 0.4 to the probability." It adds 0.4 to the log-odds; what that does to the probability depends on where you start.

### Case 3 · How much to hold back <span class="week-badge">Week 05</span> { data-toc-label="Case 3 · How much to hold back" }

A ridge regression predicts daily electricity demand in a city. Two of its features are the temperature at the airport and the temperature in the city centre, which are almost always within a degree of each other. All features are standardised.

| α | Training RMSE | Validation RMSE | Airport temp. coef. | City-centre temp. coef. |
|:--:|:--:|:--:|:--:|:--:|
| 0.01 | 4.10 | 5.60 | +14.2 | −6.5 |
| 0.1 | 4.11 | 5.55 | +12.8 | −5.1 |
| 1 | 4.15 | 5.20 | +6.0 | +1.3 |
| 10 | 4.40 | 4.95 | +3.9 | +3.5 |
| 100 | 5.30 | 5.40 | +2.6 | +2.5 |
| 1000 | 7.90 | 8.10 | +0.7 | +0.7 |

!!! abstract "Formulas you can use"
    Ridge: minimise \( \text{error} + \alpha \sum w_j^2 \) · Lasso: minimise \( \text{error} + \alpha \sum \lvert w_j \rvert \) · Gap \( = \) validation error \( - \) training error

<p class="step"><span class="level-badge level-recall">a · Recall · 2</span> What does the penalty in ridge regression punish, and what happens as α grows?</p>

<p class="step"><span class="level-badge level-analyse">b · Analyse · 3</span> Which α would you choose, and why? Describe what is happening at α = 0.01 and at α = 1000, using the gap. Why do the two temperature coefficients have opposite signs at small α?</p>

<p class="step"><span class="level-badge level-transfer">c · Transfer · 3</span> A colleague, looking at the α = 0.01 model, says "a hotter city centre lowers demand". Reply. Then say what would happen to the two temperature coefficients with lasso instead of ridge, and why the features had to be standardised before fitting.</p>

??? tip "Hint"
    Two nearly identical columns can be given almost any pair of weights that add up to the same total.

??? success "A strong answer"
    **a.** It punishes large coefficients: the model pays for every unit of weight it uses, so it prefers small, shared weights. As α grows the coefficients shrink towards zero and the model becomes simpler; at very large α it ignores the features almost entirely.

    **b.** α = 10: the lowest validation RMSE (4.95). At α = 0.01 the gap is \(5.60 - 4.10 = 1.50\): the model fits the training data closely and some of that is noise, so it overfits. At α = 1000 the gap is only 0.20 but both errors are high (7.90 and 8.10): the model is too constrained to fit even the training data, so it underfits. At small α the two temperatures carry the same information, so the model can give one a large positive weight and the other a negative one; the total effect of temperature is what matters (about +7.7 at α = 0.01, +7.4 at α = 10), and how it is split is close to arbitrary.

    **c.** The negative sign means nothing on its own. The two columns move together, so the model is mostly using their difference, a small and noisy quantity, and the negative weight is paid back by the large positive one. In the chosen α = 10 model, both are positive and similar. With lasso, one of the two would probably be set to zero and the other would carry the whole effect, and which one survives could change with a small change in the data. Standardising matters because the penalty is on the size of the coefficients: without it, a feature measured in small units needs a large coefficient and is punished more, for no reason that has anything to do with the problem.

    **What earns the marks.** a (2): large weights punished, simpler model as α grows. b (3): α = 10 chosen from validation, overfitting and underfitting read correctly from the gap and the errors, and the explanation of opposite signs. c (3): the reply to the colleague, lasso keeping one of the pair, and why scaling matters for the penalty.

    **Common wrong turn.** Choosing α = 100 or 1000 because "the gap is smallest". A small gap with large errors is underfitting, not success.

---

## Memorising, and how to stop it { .section-label }

### Case 4 · Depth and the gap <span class="week-badge">Week 06</span> { data-toc-label="Case 4 · Depth and the gap" }

A decision tree predicts delivery time in minutes. Errors are MAE in minutes.

| Max depth | 1 | 2 | 4 | 6 | 8 | 12 | 16 | no limit |
|---|:--:|:--:|:--:|:--:|:--:|:--:|:--:|:--:|
| Training MAE | 14.1 | 11.8 | 8.9 | 7.0 | 5.2 | 2.9 | 1.1 | 0.0 |
| Validation MAE | 14.3 | 12.0 | 9.6 | 8.7 | 9.0 | 10.4 | 11.9 | 13.2 |

!!! abstract "Formulas you can use"
    Gap \( = \) validation error \( - \) training error

<p class="step"><span class="level-badge level-recall">a · Recall · 2</span> Define underfitting and overfitting in terms of training and validation error.</p>

<p class="step"><span class="level-badge level-analyse">b · Analyse · 3</span> Calculate the gap at every depth. Which depth would you choose? Which depths underfit, and which overfit?</p>

<p class="step"><span class="level-badge level-transfer">c · Transfer · 3</span> A colleague wants the unlimited tree "because its training error is zero". Reply. Then: you receive ten times as much data. How do you expect the table to change, and what happens to the best depth?</p>

??? tip "Hint"
    Watch where the validation error stops falling while the training error keeps going down.

??? success "A strong answer"
    **a.** Underfitting: the model is too simple, so both training and validation errors are high and close together. Overfitting: the model fits the training data much better than new data, so training error is low and validation error is clearly higher, and rising as the model grows.

    **b.** Gaps: 0.2, 0.2, 0.7, 1.7, 3.8, 7.5, 10.8, 13.2. Choose depth 6, the lowest validation error (8.7). Depths 1 and 2 underfit: high errors, tiny gap. From depth 8 on, the model overfits: validation error rises while training error keeps falling, and the gap grows quickly.

    **c.** A training error of zero means the tree has memorised every delivery, including the noise. On new deliveries it is worse than a depth-2 tree (13.2 against 12.0). The number that matters is validation error, and on that the unlimited tree is one of the worst. With ten times as much data, each leaf holds more deliveries, so deep trees memorise less: gaps shrink at every depth, the validation error of deeper trees falls, and the best depth is likely to move deeper, with a lower best error. I would re-run the sweep rather than keep depth 6.

    **What earns the marks.** a (2): both definitions in terms of the two errors. b (3): the gaps, depth 6 from validation, and correct ranges for under- and overfitting. c (3): why zero training error is not a goal, and the correct direction of change with more data.

    **Common wrong turn.** Choosing the depth with the smallest gap. Depth 1 has a tiny gap and is the worst model in the table.

### Case 5 · Would more data help? <span class="week-badge">Week 06</span> { data-toc-label="Case 5 · Would more data help?" }

Two models were trained on growing amounts of data. Errors are RMSE, lower is better.

| Training rows | 1,000 | 5,000 | 20,000 | 80,000 |
|---|:--:|:--:|:--:|:--:|
| **Model A** (linear) · training | 10.2 | 10.9 | 11.3 | 11.4 |
| **Model A** (linear) · validation | 12.5 | 11.8 | 11.6 | 11.5 |
| **Model B** (large tree ensemble) · training | 0.5 | 1.2 | 2.0 | 2.8 |
| **Model B** (large tree ensemble) · validation | 15.0 | 12.1 | 10.2 | 9.1 |

<p class="step"><span class="level-badge level-recall">a · Recall · 2</span> What is error from bias and error from variance, in plain words? Which one does more data reduce?</p>

<p class="step"><span class="level-badge level-analyse">b · Analyse · 3</span> For each model, what is the gap at 80,000 rows, and how much did validation error improve from 20,000 to 80,000? Which model is limited by bias and which by variance?</p>

<p class="step"><span class="level-badge level-transfer">c · Transfer · 3</span> The team can spend the next three months either collecting four times as much data or adding better features. What do you recommend for each model? If the business insists on Model A because it can be explained, what is the only way to improve it?</p>

??? tip "Hint"
    A model whose training and validation errors have met cannot be helped by more of the same data.

??? success "A strong answer"
    **a.** Bias error: the model is too simple to represent the pattern, so it is wrong in the same way however much data it sees. Variance error: the model is flexible enough to fit the noise in its particular training set, so it changes a lot with the data. More data reduces variance, not bias.

    **b.** Model A: gap \(11.5 - 11.4 = 0.1\); validation improved by only 0.1 from 20,000 to 80,000. The two curves have met: it is limited by bias. Model B: gap \(9.1 - 2.8 = 6.3\); validation improved by 1.1, and is still falling: it is limited by variance and is still learning from new rows.

    **c.** Model A: do not collect data; four times as much would buy almost nothing. Add features, or let it use interactions and non-linear terms, so it can represent more of the pattern. Model B: more data is likely to help (its validation error is still falling, though by less each time, so expect a smaller gain than the last 1.1); better features would help too. If the business insists on Model A, the only lever is what the model is given: better features, transformations, interactions. Collecting data is the wrong project for it.

    **What earns the marks.** a (2): both errors in plain words, and "more data reduces variance". b (3): both gaps and both improvements, and the correct diagnosis for each model. c (3): a different recommendation per model, each justified by the curves, and features as the only route for Model A.

    **Common wrong turn.** "Model B overfits, so use Model A." Model B already has the lower validation error, and it is the one that more data would improve.

### Case 6 · Reading a small tree <span class="week-badge">Week 06</span> { data-toc-label="Case 6 · Reading a small tree" }

A tree predicts whether a loan applicant will default. Each leaf shows how many training applicants reached it, and what share of them defaulted.

```text
deposit paid?
├── no  → previous defaults ≥ 1?
│         ├── yes → leaf A: 620 applicants, 41% defaulted
│         └── no  → monthly income < 1,200?
│                   ├── yes → age < 19.5?
│                   │         ├── yes → leaf B:     2 applicants, 100% defaulted
│                   │         └── no  → leaf C:   380 applicants,  18% defaulted
│                   └── no  → leaf D: 3,000 applicants, 6% defaulted
└── yes → leaf E: 1,500 applicants, 2% defaulted
```

!!! abstract "Formulas you can use"
    Leaf prediction \( = \) share of positives in the leaf · Merging two leaves: \( \frac{n_1 r_1 + n_2 r_2}{n_1 + n_2} \)

<p class="step"><span class="level-badge level-recall">a · Recall · 2</span> How does a tree make a prediction for a new applicant? What does the setting <code>min_samples_leaf</code> control?</p>

<p class="step"><span class="level-badge level-analyse">b · Analyse · 3</span> Predict for two applicants: both paid no deposit, have no previous defaults and earn 900 a month; one is 19, the other 20. What is wrong with the tree, and which leaf shows it?</p>

<p class="step"><span class="level-badge level-transfer">c · Transfer · 3</span> You refit with <code>min_samples_leaf=50</code>. What happens to leaves B and C, and what is the new prediction for both applicants? The bank must explain each decision to the applicant; a random forest scores clearly better than this tree. Which do you deliver, and how?</p>

??? tip "Hint"
    How much evidence is a leaf with two applicants?

??? success "A strong answer"
    **a.** The applicant is sent down the tree, answering one question at each split, until a leaf is reached. The prediction is that leaf's share of defaults among the training applicants who ended there. `min_samples_leaf` sets the fewest training rows a leaf may hold, so the tree cannot make a leaf out of a handful of cases.

    **b.** The 19-year-old reaches leaf B: predicted 100% default. The 20-year-old reaches leaf C: 18%. One year of age moves the prediction from 18% to 100%, on the evidence of **two** people. Leaf B is the tree memorising two individuals, not a pattern; it is overfitting.

    **c.** Leaf B cannot exist with fewer than 50 applicants, so the age split disappears and B and C become one leaf: \((2 \times 1.00 + 380 \times 0.18) / 382 \approx 0.184\). Both applicants now get 18.4%. For the bank: if every decision must be explained, the small tree's path can be read out ("no deposit, no previous defaults, income under 1,200: 18% of similar applicants defaulted"), which a forest cannot give directly. I would deliver the pruned tree if the explanation is a legal requirement and its score is acceptable, or the forest for ranking with explanations produced separately, and I would state the score cost of each choice so the bank decides knowingly.

    **What earns the marks.** a (2): how a prediction is read off, and what `min_samples_leaf` does. b (3): both predictions, and leaf B identified as overfitting with the reason (two applicants). c (3): 18.4% with the working, and a decision on tree or forest that weighs explanation against score.

    **Common wrong turn.** "Remove age from the data." The problem is not age; it is a leaf built on two people. The same thing could happen with any feature.

### Case 7 · One tree, or a hundred <span class="week-badge">Week 06</span> { data-toc-label="Case 7 · One tree, or a hundred" }

Several models predict whether a customer will respond to an offer. About 20% respond. Scores are validation PR AUC, higher is better.

| Model | Training | Validation |
|---|:--:|:--:|
| One tree, no depth limit | 1.00 | 0.61 |
| 200 bagged trees, all columns at every split | 1.00 | 0.77 |
| Random forest, 30% of columns per split, 5 trees | 0.98 | 0.72 |
| Random forest, 30% of columns per split, 50 trees | 1.00 | 0.80 |
| Random forest, 30% of columns per split, 200 trees | 1.00 | 0.81 |
| Random forest, 30% of columns per split, 500 trees | 1.00 | 0.81 |

For one customer, five trees of the forest predict 0.9, 0.1, 0.8, 0.2 and 0.7.

!!! abstract "Formulas you can use"
    Forest prediction \( = \frac{1}{T} \sum_t \hat y_t \) · No-skill PR AUC \( = \) positive rate

<p class="step"><span class="level-badge level-recall">a · Recall · 2</span> What is bagging? What does showing each split only some of the columns add to it?</p>

<p class="step"><span class="level-badge level-analyse">b · Analyse · 3</span> What does the five-tree forest predict for that customer, and what does the spread of the five answers tell you? Why does the score rise from 5 to 50 trees but not from 200 to 500? Why does the forest beat the bagged trees?</p>

<p class="step"><span class="level-badge level-transfer">c · Transfer · 3</span> A colleague proposes averaging 200 trees of depth 2. Will that help as much? Then: the model must run on a phone and answer in a few milliseconds, and 500 trees is too slow. What do you choose?</p>

??? tip "Hint"
    Averaging cancels out the errors in which trees disagree. What about errors they all share?

??? success "A strong answer"
    **a.** Bagging trains many trees, each on a different random sample of the training rows, and averages their predictions. Showing each split only some of the columns forces the trees to differ further: a strong feature cannot be the first split of every tree, so the trees make different mistakes.

    **b.** \((0.9 + 0.1 + 0.8 + 0.2 + 0.7) / 5 = 0.54\). The answers range from 0.1 to 0.9: each deep tree is very unsure about this customer, which is exactly the variance that averaging reduces. From 5 to 50 trees, more and more of those individual errors cancel; by 200, the average has settled, and more trees only repeat it. The forest beats plain bagging (0.81 against 0.77) because bagged trees on all columns all start with the same strong splits and so make similar mistakes, and similar mistakes do not cancel.

    **c.** No. Depth-2 trees are too simple: they are wrong in the same way (bias), and averaging 200 copies of the same mistake leaves the mistake. Averaging fixes variance, not bias. For the phone, the table shows 50 trees score 0.80 against 0.81 for 200 or 500; I would ship 50 trees (or fewer, after measuring the time per prediction on the phone), and say the cost is about 0.01 of PR AUC.

    **What earns the marks.** a (2): bagging, and why column sampling helps. b (3): 0.54, the spread as variance, the levelling-off, and the decorrelation reason. c (3): "averaging reduces variance, not bias" applied to depth 2, and a choice for the phone justified with the table.

    **Common wrong turn.** "The forest overfits: its training score is 1.00." Training score says little for a forest; its validation score is the best in the table.

---

## Searching, comparing, choosing { .section-label }

### Case 8 · The step size <span class="week-badge">Week 07</span> { data-toc-label="Case 8 · The step size" }

A gradient-boosted model was trained three times with different learning rates. The table shows validation error (lower is better) after a given number of rounds.

| Rounds | 10 | 50 | 100 | 300 | 1,000 |
|---|:--:|:--:|:--:|:--:|:--:|
| Learning rate 1.0 | 9.8 | 10.6 | 11.2 | 12.4 | 14.0 |
| Learning rate 0.1 | 13.5 | 9.9 | 9.3 | **9.1** | 9.2 |
| Learning rate 0.01 | 19.8 | 17.0 | 14.6 | 10.9 | 9.4 |

!!! abstract "Formulas you can use"
    \( F_m(x) = F_{m-1}(x) + \eta \, h_m(x) \) · A learning rate ten times smaller needs roughly ten times as many rounds

<p class="step"><span class="level-badge level-recall">a · Recall · 2</span> What does the learning rate control in boosting? What does early stopping do?</p>

<p class="step"><span class="level-badge level-analyse">b · Analyse · 3</span> For each learning rate, give the best number of rounds in the table and its error, and say in one word what is happening (overshooting, about right, not there yet). Which run and round would you keep?</p>

<p class="step"><span class="level-badge level-transfer">c · Transfer · 3</span> The data is ordered in time. Early stopping that watched a random 10% of the training rows stopped the 0.1 run at 900 rounds. Why so late, and how would you set early stopping instead? Roughly how many rounds would the 0.01 run need to reach its best?</p>

??? tip "Hint"
    The random 10% was booked, sold or recorded in the same period as the rest of training.

??? success "A strong answer"
    **a.** Each round adds a small tree that corrects the current errors; the learning rate is the share of that correction actually kept. Large steps learn fast and overshoot; small steps are careful but need many rounds. Early stopping watches the score on held-out data during training and stops when it has not improved for a set number of rounds.

    **b.** 1.0: best 9.8 at 10 rounds, then worse every time: overshooting. 0.1: best 9.1 at 300 rounds, nearly flat after: about right. 0.01: 9.4 at 1,000 and still falling: not there yet. Keep the 0.1 run at 300 rounds.

    **c.** The random slice comes from the same period as the rest of training and shares its patterns, so the model keeps "improving" on it long after it has stopped improving on later data. On a time-ordered problem, early stopping should watch the **latest** part of the training period, or the number of rounds should be read from the validation curve as in the table. Since 0.1 needed about 300 rounds, 0.01 would need roughly ten times as many, about 3,000, to reach a similar best, for little or no gain.

    **What earns the marks.** a (2): the learning rate as step size, and what early stopping does. b (3): the three best points, three correct labels, and the choice. c (3): why a random slice from the training period stops late, a time-aware alternative, and about 3,000 rounds.

    **Common wrong turn.** "Use the smallest learning rate, it is the most accurate." In this table it is not better, only slower.

### Case 9 · Two rankings of importance <span class="week-badge">Week 06</span> <span class="week-badge">Week 07</span> { data-toc-label="Case 9 · Two rankings of importance" }

A tree model predicts whether a customer will leave. A column of random numbers was added on purpose, as a check. Two importance rankings were computed.

| Feature | Built-in importance (from training) | Permutation importance (drop in validation PR AUC) |
|---|:--:|:--:|
| Postcode (900 different values) | 0.31 | 0.004 |
| Monthly charge | 0.22 | 0.030 |
| Months as a customer | 0.18 | 0.051 |
| Random numbers | 0.12 | −0.001 |
| Contract type (3 values) | 0.09 | 0.084 |
| Others | 0.08 | 0.010 |

!!! abstract "Formulas you can use"
    Permutation importance \( = \) validation score \( - \) validation score with one column shuffled

<p class="step"><span class="level-badge level-recall">a · Recall · 2</span> How is each importance computed, in one sentence each?</p>

<p class="step"><span class="level-badge level-analyse">b · Analyse · 3</span> Why do the two rankings disagree so much about postcode and contract type? What does the row of random numbers prove? What does a negative permutation importance mean?</p>

<p class="step"><span class="level-badge level-transfer">c · Transfer · 3</span> The manager asks two things: "Can we drop postcode to simplify the system?" and "Contract type matters most, so if we move customers to yearly contracts, fewer will leave, right?" Answer both.</p>

??? tip "Hint"
    A column with 900 values offers the tree hundreds of places to split, on training data.

??? success "A strong answer"
    **a.** Built-in importance adds up how much each feature reduced the error at the splits where the tree used it, on the training data. Permutation importance shuffles one column in the validation data and measures how much the score drops.

    **b.** Built-in importance rewards features that offer many split points, like a postcode with 900 values or any continuous column, and it is measured on training data, where splits on noise also "help". Permutation importance is measured on data the model has not seen, so it only rewards what generalises: contract type, with three values, is what the model really relies on. The random column proves the point: it has no information at all, yet the built-in ranking gives it 0.12, more than contract type. A negative permutation importance means shuffling the column made no real difference; the small negative value is noise, so it reads as zero.

    **c.** *Drop postcode?* Probably yes: shuffling it costs only 0.004 of PR AUC. I would confirm by refitting without it and comparing on validation before deciding. *Yearly contracts?* Not from this. Importance measures how much the **model** relies on a feature to predict, not what would happen if we changed it. Customers on yearly contracts may differ in many ways (they may have been more committed from the start). Whether moving people to yearly contracts reduces leaving would need a test, such as offering it to a random half.

    **What earns the marks.** a (2): both methods, with training against validation. b (3): the split-point bias and the training-data reason, the random column as evidence, negative as noise. c (3): a decision on postcode with a check, and "importance is not cause" with a way to find out.

    **Common wrong turn.** Trusting the built-in ranking because it "comes from the model". The random column shows it can rank noise above a real feature.

### Case 10 · Choose, then test once <span class="week-badge">Week 08</span> { data-toc-label="Case 10 · Choose, then test once" }

Three models predict the number of daily orders. Each was scored on three validation windows (MAE, lower is better). The team tried a different number of settings for each.

| Model | Settings tried | Window 1 | Window 2 | Window 3 |
|---|:--:|:--:|:--:|:--:|
| Linear regression | 1 | 12.4 | 12.6 | 12.5 |
| Random forest | 6 | 10.9 | 11.8 | 13.4 |
| Gradient boosting | 200 | 10.1 | 10.6 | 11.0 |

Gradient boosting was then scored once on the test period: MAE 11.9.

!!! abstract "Formulas you can use"
    Mean over windows · Spread \( = \) worst window \( - \) best window

<p class="step"><span class="level-badge level-recall">a · Recall · 2</span> Why is the test set used only once? What does an "equal tuning budget" mean, and why does it matter?</p>

<p class="step"><span class="level-badge level-analyse">b · Analyse · 3</span> Calculate the mean and spread for each model. Rank them. Is the comparison fair? Does the answer change your ranking?</p>

<p class="step"><span class="level-badge level-transfer">c · Transfer · 3</span> Which model do you deliver, and what error do you report? After seeing 11.9, a colleague wants to try 50 more settings and "check the test set again". Reply.</p>

??? tip "Hint"
    Look at the worst window of each model, not only the average. Then ask why the test error is higher than every validation window.

??? success "A strong answer"
    **a.** Every time a decision is made after looking at the test score, the test set becomes part of the choosing, and its score stops being an honest estimate of new data. An equal tuning budget means each model gets the same number of settings tried; otherwise the model searched hardest can win partly because it had more chances to be lucky on validation.

    **b.** Linear: mean 12.50, spread 0.2. Forest: mean 12.03, spread 2.5. Boosting: mean 10.57, spread 0.9. On the mean: boosting, then forest, then linear. The comparison is not fair: boosting had 200 tries, the forest 6, the linear model 1, so part of boosting's lead comes from the search. It probably still wins: its **worst** window (11.0) is better than the forest's or the linear model's average. The forest is worrying for a different reason: its error grows from window to window (10.9, 11.8, 13.4), so it may be getting worse over time.

    **c.** I would deliver gradient boosting, and report **11.9** as the expected error, not 10.57. The test period is later and untouched; the validation average was flattered by choosing among 200 settings. I would also mention that the linear model is about 1.9 worse on the validation mean but the steadiest of the three, in case an explainable fallback is needed. To the colleague: no. If we tune again and look at the test set again, 11.9 is no longer honest, and neither is the next number. More settings must be chosen on the validation windows only, and the test set is now spent; a fresh, later period would be needed for a new honest estimate.

    **What earns the marks.** a (2): why the test is used once, and what an equal budget prevents. b (3): three means and spreads, the ranking, the unequal budget noticed, and the forest's trend. c (3): boosting with 11.9 reported and why it differs from validation, and a clear refusal to reuse the test set with what to do instead.

    **Common wrong turn.** Reporting the best validation window (10.1), or the validation average, as the model's expected error.

---

## After this set { .section-label }

<div class="outcomes">
  <div class="outcome"><b>Mark yourself step by step.</b> If you lose marks mostly in <b>a</b>, reread the week. If mostly in <b>b</b>, redo the calculation with the formula sheet open. If mostly in <b>c</b>, practise saying what you would <i>do</i>, not just what is true.</div>
  <div class="outcome"><b>Change one fact and answer again.</b> Ten times more data, a smaller learning rate, a feature with a thousand values. Step c on the exam is exactly that.</div>
  <div class="outcome"><b>Try them on your own project.</b> Ask cases 4, 9 and 10 about your Project 2 models, and see whether your answers hold.</div>
</div>

**Next:** [Block 1 cases](block-1.md) · [formula sheet](formulas.md) · [the exam format](index.md)
