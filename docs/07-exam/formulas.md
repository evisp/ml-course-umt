# Formula sheet

<p class="block-sub">Every formula the cases use, and what each one is for. The same sheet is printed on the exam paper.</p>

You do not need to remember any of this. You need to know which line answers the question in front of you, and what the number means once you have it.

## Counting right and wrong { .section-label }

For a yes/no prediction, every case falls in one of four cells.

| | Actually positive | Actually negative |
|---|:--:|:--:|
| **Flagged** | TP · true positive | FP · false positive (false alarm) |
| **Not flagged** | FN · false negative (miss) | TN · true negative |

| Quantity | Formula | Answers the question |
|---|---|---|
| Accuracy | \( \dfrac{TP + TN}{TP + FP + FN + TN} \) | What share of all cases is labelled correctly? |
| Precision | \( \dfrac{TP}{TP + FP} \) | Of the cases we flagged, how many were real? |
| Recall | \( \dfrac{TP}{TP + FN} \) | Of the real cases, how many did we flag? |
| False-alarm rate | \( \dfrac{FP}{FP + TN} \) | Of the negative cases, how many did we flag by mistake? |
| F1 | \( \dfrac{2 \cdot \text{precision} \cdot \text{recall}}{\text{precision} + \text{recall}} \) | One number that is low if either precision or recall is low |
| Positive rate (prevalence) | \( \dfrac{TP + FN}{\text{all cases}} \) | How common is the positive class? |
| Lift | \( \dfrac{\text{precision among flagged}}{\text{positive rate}} \) | How many times better than flagging at random? |

**No-skill references.** Flagging nothing has accuracy \(1 - \text{positive rate}\). A model with no skill has PR AUC equal to the positive rate, and lift 1.

## Costs and decisions { .section-label }

| Quantity | Formula | Use it to |
|---|---|---|
| Cost of a decision rule | \( FP \cdot c_{FP} + FN \cdot c_{FN} \) (add \( TP \cdot c_{TP} \) if acting on a true case also costs) | Compare a model with "flag everything" or "flag nothing" |
| Break-even precision | \( \dfrac{\text{cost of acting on one case}}{\text{cost of missing one real case}} \) | A flag pays, on average, only if precision is above this |
| Counts from rates | \( TP = \text{recall} \times \text{positives} \), \( FP = \text{false-alarm rate} \times \text{negatives} \) | Work out what happens when the positive rate changes |
| Top-\(k\) recall limit | \( \text{recall} \le \dfrac{k}{\text{positives}} \) | See the most a list of \(k\) cases can catch |

## Errors for numbers { .section-label }

| Quantity | Formula | Answers the question |
|---|---|---|
| MAE | \( \dfrac{1}{n}\sum \lvert y - \hat y \rvert \) | How far off is a typical prediction, in the target's units? |
| RMSE | \( \sqrt{\dfrac{1}{n}\sum (y - \hat y)^2} \) | The same, but large errors count more |
| \(R^2\) | \( 1 - \dfrac{\sum (y - \hat y)^2}{\sum (y - \bar y)^2} \) | What share of the variation is explained, compared with predicting the mean? |
| Train–validation gap | \( \text{validation error} - \text{training error} \) | How much of the training score was memorised? |

## Linear and logistic models { .section-label }

| Quantity | Formula | Use it to |
|---|---|---|
| Standardised value | \( z = \dfrac{x - \text{mean}}{\text{standard deviation}} \) | Put a feature on the scale its coefficient was learned on |
| Linear prediction | \( \hat y = b + w_1 z_1 + w_2 z_2 + \dots \) | Compute one prediction from coefficients |
| Effect of one original unit | \( \dfrac{w}{\text{standard deviation}} \) | Turn a coefficient per standard deviation into one per unit |
| Log-odds (logistic) | \( s = b + w_1 x_1 + w_2 x_2 + \dots \) | The score before it becomes a probability |
| Probability | \( p = \dfrac{1}{1 + e^{-s}} \) | Turn a log-odds score into a probability |
| Odds | \( \dfrac{p}{1 - p} \) | "How many to one" |
| Odds multiplier | \( e^{w} \) | How the odds change when a feature rises by one unit |

Useful values: \(e^{0.1} \approx 1.11\), \(e^{-0.1} \approx 0.90\), \(e^{0.3} \approx 1.35\), \(e^{0.4} \approx 1.49\), \(e^{0.5} \approx 1.65\), \(e^{1} \approx 2.72\), \(e^{-0.3} \approx 0.74\).

## Regularisation { .section-label }

| Model | What it minimises | Effect |
|---|---|---|
| Ridge | \( \text{error} + \alpha \sum w_j^2 \) | Shrinks all coefficients towards zero, shares weight between correlated features |
| Lasso | \( \text{error} + \alpha \sum \lvert w_j \rvert \) | Shrinks, and sets some coefficients exactly to zero |

Larger \(\alpha\) means a simpler model. \(\alpha = 0\) is the unregularised model.

## Trees, forests and boosting { .section-label }

| Quantity | Formula | Use it to |
|---|---|---|
| Leaf prediction | mean of the target in the leaf (regression), share of positives in the leaf (classification) | Read a prediction off a tree |
| Merging leaves | \( \dfrac{n_1 r_1 + n_2 r_2}{n_1 + n_2} \) | Find the prediction of two leaves joined into one |
| Forest prediction | \( \dfrac{1}{T}\sum_{t=1}^{T} \hat y_t \) | Average the trees |
| Boosting update | \( F_m(x) = F_{m-1}(x) + \eta \, h_m(x) \) | Each round adds a small tree \(h_m\), scaled by the learning rate \(\eta\) |
| Rounds and step size | halving \(\eta\) roughly doubles the rounds needed | Plan the number of rounds |

## Unlabeled data { .section-label }

| Quantity | Formula | Use it to |
|---|---|---|
| Distance between two rows | \( d(x, y) = \sqrt{(x_1 - y_1)^2 + (x_2 - y_2)^2 + \dots} \) | Decide which rows are close; every column counts in its own units |
| Cluster centre | the mean of the rows in the cluster | Move a centre in k-means |
| Inertia | \( \sum \text{(squared distance from each row to its centre)} \) | Measure how tight a clustering is; it always falls as \(k\) grows |
| Silhouette of a row | \( s = \dfrac{b - a}{\max(a, b)} \), with \(a\) the mean distance to its own cluster and \(b\) to the nearest other one | See whether a row is well placed (near 1), on a border (near 0) or misplaced (negative) |
| Silhouette of a clustering | the average of \(s\) over all rows | Compare numbers of clusters by separation |
| Adjusted Rand index | 1 for identical groupings, about 0 for chance agreement | Compare two clusterings, or a clustering with a label kept aside |
| Explained variance ratio | the share of the total spread carried by one component | See how much a component keeps |
| Cumulative share | the sum of the first \(k\) ratios | Choose how many components to keep |
| Score on a component | \( \sum \text{loading} \times \text{standardised value} \) | Place a row along a component |
| Rebuild | average row \( + \) the scores times the components | See what \(k\) components keep; a large rebuild error marks an unusual row |
| Storage saving | \( \dfrac{\text{original columns}}{k} \) | Say how much smaller the data becomes |
| Rows flagged | contamination \( \times \) number of rows | Know in advance how many rows an isolation forest will flag |

## Comparing and choosing { .section-label }

| Quantity | Formula | Use it to |
|---|---|---|
| Bootstrap interval | the 2.5th and 97.5th percentiles of the score over many resamples of the test set | Say how much a score could move on another sample |
| Paired difference | compute both models on the **same** resamples, then the interval of \( \text{score}_B - \text{score}_A \) | Decide whether one model is really better |
| Permutation importance | \( \text{score before} - \text{score with one column shuffled} \), on validation data | Measure how much the model relies on a feature |
| Mean and spread over windows | average score, and best minus worst | Prefer a model that is good **and** steady across periods |
