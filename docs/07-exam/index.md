# Exam

<p class="block-sub">Five cases, forty points, on your own. You get a situation, work something out from it, and decide what to do.</p>

The exam is the one part of this course no team can carry for you. It does not ask you to repeat a definition and stop there. Each question gives you something concrete — a confusion matrix, a table of scores, a few lines of code, a description of a problem — and asks you to read it, calculate from it, and make a decision you can defend.

You will never need to remember a formula. The ones you need are printed with each question here, collected on the [formula sheet](formulas.md), and printed on the exam paper. What you need is to know which one applies, and what the number means once you have it.

## What it looks like { .section-label }

<div class="points-bar">
  <div class="points-seg" style="flex: 10"><b>10</b><span>Recall</span></div>
  <div class="points-seg" style="flex: 15"><b>15</b><span>Analyse</span></div>
  <div class="points-seg" style="flex: 15"><b>15</b><span>Transfer</span></div>
</div>

<div class="points-legend">
  <span class="legend-item">Five cases × eight points · individual · closed book, except one page of notes you write yourself</span>
</div>

Every case has the same three steps, and each step is marked separately. If you cannot remember what a term means, you can still earn the marks for the calculation and the decision.

| Step | Level | What you do | Points |
|:--:|---|---|:--:|
| **a** | <span class="level-badge level-recall">Recall</span> | Say what the idea in the situation is, in plain words | 2 |
| **b** | <span class="level-badge level-analyse">Analyse</span> | Calculate or read something from what you are given, and say what it shows | 3 |
| **c** | <span class="level-badge level-transfer">Transfer</span> | Decide what to do, usually after something in the situation changes | 3 |

## One situation, three levels { .section-label }

> A model screens 1,000 job applications, of which 50 are strong. It shortlists 80, and 40 of those are strong.

<p class="step"><span class="level-badge level-recall">a · Recall · 2</span> What do precision and recall mean for this shortlist?</p>

<p class="step"><span class="level-badge level-analyse">b · Analyse · 3</span> Calculate both. Is the shortlist mostly right, mostly complete, or both?</p>

<p class="step"><span class="level-badge level-transfer">c · Transfer · 3</span> The recruiter now has time for only 20 interviews. How do you choose the 20, and what happens to precision and recall?</p>

??? success "How these would be answered"
    **a.** Precision: of the 80 shortlisted, how many are strong. Recall: of the 50 strong applicants, how many made the shortlist.

    **b.** Precision = 40 / 80 = 0.50. Recall = 40 / 50 = 0.80. The list is fairly complete, but half of it is noise.

    **c.** Take the 20 with the highest scores, not a random 20 from the 80 and not a fixed threshold. Recall can now be at most 20 / 50 = 0.40, so it must fall. Precision should rise, because the highest-scored applications are usually the most reliably strong. The number to report to the recruiter is how many of the 20 are strong.

    Notice that **c** cannot be answered from a definition alone. That is where most of the marks sit.

## The path { .section-label }

Each block adds a bank of cases on what it taught. They are not the exam questions. They are the same kind of question, on situations from many fields, so that no answer depends on remembering one dataset.

<div class="roadmap-track">
  <div class="track-seg seg-1"><span class="track-weeks">Weeks 01–04</span><b>Block 1</b><br>Metrics, costs, missing data, leakage, splits, uncertainty</div>
  <div class="track-seg seg-2"><span class="track-weeks">Weeks 05–08</span><b>Block 2</b><br>Linear models, overfitting, trees, forests, boosting, choosing</div>
  <div class="track-seg seg-3"><span class="track-weeks">Weeks 09–14</span><b>Block 3</b><br>Clustering, dimensionality reduction, unusual cases, systems</div>
  <div class="track-seg seg-project"><span class="track-weeks">Before the exam</span><b>Mock exam</b><br>Five new cases, timed</div>
</div>

<div class="grid cards" markdown>

-   :material-database-cog:{ .lg .middle } **Block 1 · Data & Pipeline**

    ---

    Ten cases: confusion matrices and costs, a shift in the positive rate, missing values, features from the future, splits, leaks in code, joins, and whether an improvement is real.

    [:octicons-arrow-right-24: Block 1 cases](block-1.md)

-   :material-chart-bell-curve:{ .lg .middle } **Block 2 · Models & Optimization**

    ---

    Ten cases: reading coefficients and odds, regularisation, the train–validation gap, learning curves, trees and forests, the learning rate, importance, and choosing a model.

    [:octicons-arrow-right-24: Block 2 cases](block-2.md)

-   :material-shape-outline:{ .lg .middle } **Block 3 · Representation & Systems**

    ---

    Ten cases: distances and scaling, k-means by hand, choosing the number of groups, the silhouette, naming segments, components, reading a t-SNE map, and finding the unusual rows.

    [:octicons-arrow-right-24: Block 3 cases](block-3.md)

-   :material-function-variant:{ .lg .middle } **Formula sheet**

    ---

    Every formula the cases use, on one page, with what each one is for. The same sheet is printed on the exam.

    [:octicons-arrow-right-24: Formula sheet](formulas.md)

</div>

The **mock exam**, one full paper of five new cases to sit under timed conditions, is published before the exam period.

## Situations to expect { .section-label }

Every case starts from one of these. If you can read each kind and say what it tells you, you are ready.

| You are given | You will be asked to |
|---|---|
| A confusion matrix, or counts of right and wrong | Calculate precision, recall, accuracy or cost; compare with doing nothing |
| A table of train and validation scores | Find where a model underfits or overfits, and choose a setting |
| A learning curve, as a table | Say whether more data, or a different model, would help |
| A table of missing values | Decide how to handle each column, and where the handling is fitted |
| A list of features | Decide which are known at the moment of prediction |
| A few lines of code | Find what is wrong, and say what it costs |
| Coefficients, a small tree, or several trees' outputs | Compute one prediction, and say what the model has learned |
| A scoreboard of models | Decide whether the comparison is fair, and which model to choose |
| Two intervals, or scores over several periods | Decide whether a difference is real |
| Rows described by a few columns, or a table of scores for several numbers of clusters | Compute distances, run a step of k-means, choose and defend a number of groups |
| Explained variance, loadings, or a map of the data | Choose how many components to keep, name a component, say what a map can and cannot show |
| A list of flagged rows | Sort them into errors, rare cases and other processes, and decide what happens to each |

## How to prepare { .section-label }

<div class="outcomes">
  <div class="outcome"><b>Start with the weeks, not the cases.</b> Every week page ends with <i>Check yourself</i> questions. If those are uncomfortable, the cases will be too.</div>
  <div class="outcome"><b>Work the cases with the answers closed.</b> Write all three steps down before you open anything. Reading a good answer and nodding is not practice.</div>
  <div class="outcome"><b>Read what earns the marks.</b> Each answer ends with how the eight points are split. Most lost marks are in step c, where an answer names the right idea but never makes a decision.</div>
  <div class="outcome"><b>Practise with the formula sheet beside you</b>, not memorising it. The skill is choosing the right formula and saying what its result means.</div>
  <div class="outcome"><b>Write your page of notes early</b>, and keep editing it. Deciding what deserves a place on it is most of the revision.</div>
</div>

!!! tip "A question that is not on the exam"
    *"What is the formula for precision?"* It is on the sheet. The exam gives you a model's counts, asks you to calculate precision, and then asks whether a team that can check only twenty cases a day should use it.
