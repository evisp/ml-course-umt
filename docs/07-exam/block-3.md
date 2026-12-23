# Block 3 · Cases

<p class="block-sub">Ten cases on clustering, dimensionality reduction and unusual rows.</p>

Each case gives you a situation and asks three things about it: what the idea is (**Recall**, 2 points), what the numbers show (**Analyse**, 3 points), and what you would do (**Transfer**, 3 points). That is the shape of every exam question. None of the cases uses a course dataset; the ideas are the same everywhere.

!!! tip "How to use this"
    Write all three steps **before** you open anything. Use the formulas given with each case; you do not need to know them by heart. Without labels, most step c answers are a choice you argue for: the marks are for the argument, not for one right number.

<span class="level-badge level-recall">Recall · 2</span> <span class="level-badge level-analyse">Analyse · 3</span> <span class="level-badge level-transfer">Transfer · 3</span> · the [formula sheet](formulas.md) has everything on one page.

---

## Clustering { .section-label }

### Case 1 · Who is close to whom? <span class="week-badge">Week 09</span> { data-toc-label="Case 1 · Who is close to whom?" }

A gym wants to group its members. Three of them:

| Member | Age (years) | Spending per year (€) |
|:--:|:--:|:--:|
| A | 25 | 600 |
| B | 52 | 620 |
| C | 27 | 1,400 |

Across all members, age has mean 38 and standard deviation 12; spending has mean €900 and standard deviation €400.

!!! abstract "Formulas you can use"
    Distance \( = \sqrt{(x_1 - y_1)^2 + (x_2 - y_2)^2} \) · Standardised value \( z = \frac{x - \text{mean}}{\text{sd}} \)

<p class="step"><span class="level-badge level-recall">a · Recall · 2</span> What distance does k-means use between two rows? Why do the units of each column matter for it?</p>

<p class="step"><span class="level-badge level-analyse">b · Analyse · 3</span> Compute the three distances (A–B, A–C, B–C) on the raw values, then on standardised values. Which pair is closest each time?</p>

<p class="step"><span class="level-badge level-transfer">c · Transfer · 3</span> Spending is very skewed: most members spend a few hundred euros and a few spend thousands. What else would you do to it before clustering, and what does that change about which members count as similar?</p>

??? tip "Hint"
    On the raw values, how big is a difference of 27 years next to a difference of €800?

??? success "A strong answer"
    **a.** The straight-line (Euclidean) distance: the square root of the sum of squared differences, column by column. Each column adds its difference in its own units, so a column measured in hundreds of euros outweighs one measured in tens of years, whatever either means.

    **b.** Raw: A–B \(= \sqrt{27^2 + 20^2} \approx 33.6\), A–C \(\approx 800.0\), B–C \(\approx 780.4\). A and B are "closest", although they are 27 years apart, because they spend almost the same. Standardised: A is (−1.08, −0.75), B is (1.17, −0.70), C is (−0.92, 1.25). A–B \(\approx 2.25\), A–C \(\approx 2.01\), B–C \(\approx 2.85\). Now A and C are closest: the same age, and a spending gap of two standard deviations counts about as much as an age gap of two.

    **c.** Take the logarithm of spending first, then standardise. On a log scale, €600 against €1,400 is "a little over twice as much", the same as €3,000 against €7,000; on the raw scale the second gap would be five times larger. Similarity becomes "spends in the same proportion" rather than "spends the same number of euros", and the few very large spenders stop deciding every distance.

    **What earns the marks.** a (2): Euclidean distance and why units matter. b (3): all six distances, near enough, and the two different closest pairs. c (3): the log transform with a reason, and what it changes about similarity.

    **Common wrong turn.** "Standardising fixes everything." It puts columns on the same scale, but it keeps the long tail: a member ten standard deviations out still dominates.

### Case 2 · K-means by hand <span class="week-badge">Week 09</span> { data-toc-label="Case 2 · K-means by hand" }

A courier wants two depots for six regular stops, at grid positions (in km):

| Stop | 1 | 2 | 3 | 4 | 5 | 6 |
|---|:--:|:--:|:--:|:--:|:--:|:--:|
| Position | (1, 1) | (1, 3) | (2, 2) | (6, 5) | (7, 7) | (8, 6) |

K-means with k = 2 starts with centres at (2, 2) and (4, 4).

!!! abstract "Formulas you can use"
    Squared distance \( = (x_1 - y_1)^2 + (x_2 - y_2)^2 \) · Centre \( = \) mean of its points · Inertia \( = \) sum of squared distances from each point to its centre

<p class="step"><span class="level-badge level-recall">a · Recall · 2</span> What are the two steps k-means repeats, and what quantity does it make smaller?</p>

<p class="step"><span class="level-badge level-analyse">b · Analyse · 3</span> Do one round: assign each stop to its nearest centre, then move each centre. Compute the inertia with the starting centres and with the moved ones. Would a second round change anything?</p>

<p class="step"><span class="level-badge level-transfer">c · Transfer · 3</span> A colleague runs k-means once and gets a much worse answer from another start. Explain how a start can end badly, and what scikit-learn does to protect you.</p>

??? tip "Hint"
    The centre at (2, 2) sits on one of the stops.

??? success "A strong answer"
    **a.** Assign every point to its nearest centre; move every centre to the mean of its points. Each step lowers the inertia, the total squared distance from points to their centres, so the process stops.

    **b.** Stops 1, 2, 3 are nearest (2, 2); stops 4, 5, 6 are nearest (4, 4). Squared distances: 2, 2, 0 and 5, 18, 20: inertia **47**. New centres: (1.33, 2) and (7, 6). Squared distances: 1.11, 1.11, 0.44 and 2, 1, 1: inertia **6.67**. A second round assigns every stop to the same centre, so nothing moves: it has converged.

    **c.** K-means only ever improves the current answer, step by step, so it stops at the first arrangement it cannot improve, which need not be the best one. For example, two starting centres inside the same group can split that group and leave the other two groups sharing one centre. Scikit-learn runs k-means several times from different random starts (`n_init`) and keeps the run with the lowest inertia, and uses a careful way of choosing starts (k-means++).

    **What earns the marks.** a (2): both steps and the inertia. b (3): the assignment, both inertias, the new centres, and convergence. c (3): why a start can end badly, with an example, and the several-starts remedy.

    **Common wrong turn.** Computing the new centres from the starting centres, or forgetting to square the distances in the inertia.

### Case 3 · How many groups? <span class="week-badge">Week 09</span> { data-toc-label="Case 3 · How many groups?" }

A supermarket clustered 8,000 loyalty-card shoppers for several values of k.

| k | 2 | 3 | 4 | 5 | 6 | 7 |
|---|:--:|:--:|:--:|:--:|:--:|:--:|
| Inertia | 41,200 | 33,900 | 28,800 | 25,600 | 23,500 | 21,900 |
| Silhouette | 0.31 | 0.27 | 0.24 | 0.25 | 0.21 | 0.20 |
| Stability (0 to 1) | 0.92 | 0.81 | 0.74 | 0.48 | 0.45 | 0.43 |
| Smallest cluster | 3,100 | 1,450 | 980 | 2 | 2 | 2 |

!!! abstract "Formulas you can use"
    Silhouette of a point \( = \frac{b - a}{\max(a, b)} \), averaged over all points · Stability: average adjusted Rand index between the clustering and clusterings of resampled data (1 = the same groups, 0 = chance)

<p class="step"><span class="level-badge level-recall">a · Recall · 2</span> What does the silhouette measure? What does stability measure?</p>

<p class="step"><span class="level-badge level-analyse">b · Analyse · 3</span> How much does the inertia fall at each step? Is there an elbow? Which k does the silhouette prefer? What goes wrong from k = 5, and why does the silhouette go <i>up</i> there?</p>

<p class="step"><span class="level-badge level-transfer">c · Transfer · 3</span> The marketing team can run at most four campaigns. Choose k, and write the one-sentence argument you would give them.</p>

??? tip "Hint"
    A cluster of two people out of 8,000.

??? success "A strong answer"
    **a.** The silhouette measures separation: how much closer each point is to its own cluster than to the next one, averaged. Stability measures repeatability: whether resampling the data gives the same groups.

    **b.** Inertia falls by 7,300, 5,100, 3,200, 2,100 and 1,600: a smooth curve with, at most, a soft bend around 4. The silhouette is highest at k = 2. From k = 5 one cluster holds just two shoppers, and stability collapses from 0.74 to 0.48. The silhouette rises slightly at 5 because two extreme shoppers in a cluster of their own are very well separated: separation, not usefulness.

    **c.** k = 4. "Four groups is the most detail the team can act on; every group has nearly a thousand shoppers or more; the groups are still fairly stable when we resample (0.74); and five groups would spend a whole segment on two unusual customers, who should be checked separately." Two groups is defensible too, if argued, but it says little the team does not already know.

    **What earns the marks.** a (2): both measures. b (3): the drops, the absence of a sharp elbow, the silhouette's preference, the tiny cluster with its explanation. c (3): a choice within the team's limit, with size, stability and the tiny cluster in the argument.

    **Common wrong turn.** Picking k = 5 because its silhouette is higher than at 4, without reading the smallest-cluster row.

### Case 4 · The silhouette of three points <span class="week-badge">Week 09</span> { data-toc-label="Case 4 · The silhouette of three points" }

A music app clustered its listeners by taste. For three listeners, *a* is the average distance to the other members of their own cluster, and *b* the average distance to the members of the nearest other cluster.

| Listener | a | b |
|:--:|:--:|:--:|
| P | 0.8 | 3.2 |
| Q | 2.0 | 2.1 |
| R | 2.6 | 1.7 |

!!! abstract "Formulas you can use"
    \( s = \frac{b - a}{\max(a, b)} \), between −1 and 1

<p class="step"><span class="level-badge level-recall">a · Recall · 2</span> In words, what are <i>a</i> and <i>b</i> for a point?</p>

<p class="step"><span class="level-badge level-analyse">b · Analyse · 3</span> Compute the silhouette of each listener. Which one is well placed, which one sits on a border, and which one is probably in the wrong cluster?</p>

<p class="step"><span class="level-badge level-transfer">c · Transfer · 3</span> One clustering of listeners has an average silhouette of 0.71, another 0.18. What does each say about the listeners? Does 0.18 make the second clustering useless?</p>

??? tip "Hint"
    A negative silhouette means *b* is smaller than *a*.

??? success "A strong answer"
    **a.** *a* is how far the point is, on average, from the rest of its own group; *b* is how far it is, on average, from the nearest group it is not in.

    **b.** P: \((3.2 - 0.8)/3.2 = 0.75\), well inside its cluster. Q: \((2.1 - 2.0)/2.1 \approx 0.05\), on the border, about as close to the next cluster as to its own. R: \((1.7 - 2.6)/2.6 \approx -0.35\), closer to another cluster than to its own: probably in the wrong one.

    **c.** At 0.71 the listeners fall into well-separated groups. At 0.18 they form one continuous cloud with denser regions, and the clusters are borders drawn through it. That is common for people, and not useless: the groups can still be stable, nameable and worth acting on. It means the borders are soft, so a listener near one should not be treated as firmly in either group.

    **What earns the marks.** a (2): both definitions. b (3): three values and three correct readings. c (3): what each value says about the data, and why a low value does not by itself condemn a segmentation.

    **Common wrong turn.** Reading the silhouette as accuracy ("the clustering is 18% correct").

### Case 5 · Name them, then check them <span class="week-badge">Week 09</span> { data-toc-label="Case 5 · Name them, then check them" }

A mobile app clustered its users into four segments. Each value is the segment's median as a multiple of the typical user's. The plan each user pays for (free or premium) was kept out of the clustering.

| | Segment A · 40% | Segment B · 22% | Segment C · 25% | Segment D · 13% |
|---|:--:|:--:|:--:|:--:|
| Sessions per week | ×0.6 | ×2.4 | ×1.6 | ×0.2 |
| Minutes per session | ×0.7 | ×1.8 | ×0.6 | ×1.9 |
| Features used | ×0.8 | ×2.0 | ×0.9 | ×0.5 |
| Purchases | ×0.2 | ×3.1 | ×1.2 | ×0.0 |
| Days since last opened | ×2.5 | ×0.3 | ×0.4 | ×6.0 |
| **Share on the premium plan** | 8% | 62% | 48% | 3% |

The adjusted Rand index between the segments and the plan is 0.21.

!!! abstract "Formulas you can use"
    Adjusted Rand index: 1 when two groupings are identical, about 0 when they agree no more than chance

<p class="step"><span class="level-badge level-recall">a · Recall · 2</span> What is a segment's profile? What does the adjusted Rand index compare?</p>

<p class="step"><span class="level-badge level-analyse">b · Analyse · 3</span> Name each segment in a few words from its profile. Which segments follow the plan, and which mix it? What does 0.21 tell you?</p>

<p class="step"><span class="level-badge level-transfer">c · Transfer · 3</span> A manager wants to (1) train a classifier that predicts each user's segment, and (2) call the clustering wrong because it does not match the plans. Answer both.</p>

??? tip "Hint"
    Read each column of the table as "what makes this group different".

??? success "A strong answer"
    **a.** A profile describes a segment by a typical value (here the median) of each column, compared with all users. The adjusted Rand index compares two ways of grouping the same users, here segments against plans.

    **b.** A: "drifting away" (fewer, shorter sessions, opened over twice as long ago). B: "power users" (more of everything, three times the purchases). C: "quick daily checkers" (frequent but short sessions). D: "dormant explorers" (long sessions long ago, nothing bought). B is mostly premium and A and D almost entirely free, but C is split nearly half and half. 0.21 says segments and plans are related, far from identical: the clustering found how people use the app, the plan records what they pay.

    **c.** (1) It can make sense: to assign new users to segments without rerunning the clustering. But the segments are a description, not a fact, so the classifier learns to copy a description; in most cases it is simpler to keep the fitted scaler and centres and assign each new user to the nearest centre. (2) No. The plan is one way of grouping users; nobody asked the clustering to find it. Segment C, where half are premium and half are not, is the interesting result: same habits, different plan, a natural group to offer an upgrade to.

    **What earns the marks.** a (2): profile and adjusted Rand index. b (3): four sensible names with evidence, the mixing segment identified, and a reading of 0.21. c (3): a careful answer to both, with nearest-centre assignment and "clusters are not classes".

    **Common wrong turn.** Naming segments by size ("the big one") or by plan, rather than from the profile.

---

## Dimensionality reduction { .section-label }

### Case 6 · How many components? <span class="week-badge">Week 10</span> { data-toc-label="Case 6 · How many components?" }

A factory records 120 sensor readings per machine every minute. PCA on a month of readings gives these explained variance ratios for the first ten components:

| Component | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
|---|:--:|:--:|:--:|:--:|:--:|:--:|:--:|:--:|:--:|:--:|
| Share of variance | 0.38 | 0.21 | 0.12 | 0.07 | 0.05 | 0.04 | 0.03 | 0.02 | 0.02 | 0.01 |

!!! abstract "Formulas you can use"
    Cumulative share after \(k\) components \( = \) sum of the first \(k\) ratios · Storage saving \( = \frac{\text{original columns}}{k} \)

<p class="step"><span class="level-badge level-recall">a · Recall · 2</span> What is a principal component, and what does its explained variance ratio say?</p>

<p class="step"><span class="level-badge level-analyse">b · Analyse · 3</span> Compute the cumulative share for one to ten components. How many keep 80%, and how many keep 90%? How many times smaller is the data in each case?</p>

<p class="step"><span class="level-badge level-transfer">c · Transfer · 3</span> Choose a number of components for three jobs: a plot for the maintenance team, clustering the machines, and compressing the archive. Then say how you would choose it if the components were going into a model that predicts breakdowns.</p>

??? tip "Hint"
    The jobs need different things from the same components.

??? success "A strong answer"
    **a.** A component is a direction through the data, a weighted mix of the original columns, chosen to carry as much of the remaining spread as possible. Its ratio is the share of the total spread it carries.

    **b.** Cumulative: 0.38, 0.59, 0.71, 0.78, 0.83, 0.87, 0.90, 0.92, 0.94, 0.95. Four components keep 78%, so **five** are needed for 80% (83%); **seven** keep 90%. The data becomes \(120/5 = 24\) times smaller, or \(120/7 \approx 17\) times.

    **c.** Plot: two components, keeping 59%; say on the plot that the rest is not shown. Clustering: five to seven, which keep 80 to 90%, so distances stay nearly the same at a fraction of the cost. Archive: as many as the accuracy of the rebuilt readings requires, probably more than ten, and check the rebuild error on the readings that matter most. For a model, treat the number like any other setting: try a few values and choose on validation data, because a component with little variance can still carry exactly the signal of a coming breakdown.

    **What earns the marks.** a (2): what a component is and what the ratio means. b (3): the cumulative shares, five and seven, and both savings. c (3): different numbers for different jobs, each with a reason, and validation for the model.

    **Common wrong turn.** One number for every job, or "always keep 95%".

### Case 7 · Reading a component <span class="week-badge">Week 10</span> { data-toc-label="Case 7 · Reading a component" }

A school ran PCA on its students' marks in six subjects, after standardising each subject. The first two components (58% and 24% of the variance) have these loadings:

| | Maths | Physics | Chemistry | Literature | History | Languages |
|---|:--:|:--:|:--:|:--:|:--:|:--:|
| Component 1 | 0.41 | 0.40 | 0.39 | 0.42 | 0.40 | 0.43 |
| Component 2 | 0.45 | 0.43 | 0.41 | −0.41 | −0.40 | −0.42 |

One student's standardised marks are: Maths 1.2, Physics 1.0, Chemistry 0.8, Literature −0.5, History −0.3, Languages −0.6.

!!! abstract "Formulas you can use"
    Score on a component \( = \sum (\text{loading} \times \text{standardised value}) \)

<p class="step"><span class="level-badge level-recall">a · Recall · 2</span> What is a loading? Why were the marks standardised before PCA?</p>

<p class="step"><span class="level-badge level-analyse">b · Analyse · 3</span> Give each component a short name from its loadings. Compute the student's score on both components, and describe the student in one sentence.</p>

<p class="step"><span class="level-badge level-transfer">c · Transfer · 3</span> A colleague ran the same PCA without standardising, on a year when one subject was marked out of 1,000 and the others out of 10. What will component 1 be, and what do you tell them?</p>

??? tip "Hint"
    Component 1 weighs every subject about equally. Component 2 has two signs.

??? success "A strong answer"
    **a.** A loading is the weight of one original column in a component: how much that column contributes to the direction. Standardising puts every subject on the same scale, so that a subject with a wider spread of marks does not decide the directions by itself.

    **b.** Component 1, all weights about equal and positive: "overall level", strong in everything or weak in everything. Component 2, sciences positive and humanities negative: "sciences against humanities". Scores: component 1 \(= 0.49 + 0.40 + 0.31 - 0.21 - 0.12 - 0.26 \approx 0.62\); component 2 \(= 0.54 + 0.43 + 0.33 + 0.21 + 0.12 + 0.25 \approx 1.88\). A student a little above average overall, with a strong lean towards the sciences.

    **c.** Component 1 will be almost exactly the subject marked out of 1,000: its spread, in its units, is about a hundred times larger than any other, so it is the direction of most variance on its own. Tell them to standardise each subject first (or convert all marks to the same scale): PCA finds spread, and spread depends on units.

    **What earns the marks.** a (2): loading and the reason for standardising. b (3): two names, both scores, and a one-sentence description. c (3): the dominating subject with the reason, and the fix.

    **Common wrong turn.** Reading component 2's negative loadings as "bad at humanities". The sign only says which way the component points; the student's score is what places them.

### Case 8 · Reading a t-SNE map <span class="week-badge">Week 10</span> { data-toc-label="Case 8 · Reading a t-SNE map" }

A shop turned 20,000 customer reviews into vectors of 384 numbers and drew them with t-SNE. On the map there are five islands. The island of delivery complaints is three times larger than the island of sizing complaints, and sits far away from it, near the island of packaging complaints. A colleague runs t-SNE again with another seed: the five islands come back, but in different places.

!!! abstract "What t-SNE does"
    Places points on the page so that each point's nearest neighbours in the full data stay near it. It does not try to keep sizes or large distances.

<p class="step"><span class="level-badge level-recall">a · Recall · 2</span> What does t-SNE try to keep when it draws a map, and what does it not try to keep?</p>

<p class="step"><span class="level-badge level-analyse">b · Analyse · 3</span> For each statement, say whether the map supports it, with a reason: (1) reviews in the same island are similar; (2) delivery complaints are three times more varied than sizing complaints; (3) delivery complaints are very different from sizing complaints; (4) delivery and packaging complaints are related; (5) there are about five kinds of review; (6) the first run was wrong.</p>

<p class="step"><span class="level-badge level-transfer">c · Transfer · 3</span> What would you report to the product team from this map, and what would you check before reporting it? A new review arrives tomorrow: can you place it on this map?</p>

??? tip "Hint"
    Only one kind of distance on a t-SNE map can be trusted.

??? success "A strong answer"
    **a.** It keeps each point's nearest neighbours close to it. It does not keep the size of groups, the distances between groups, or the empty space around them.

    **b.** (1) Supported: closeness is what t-SNE keeps. (2) Not supported: island size means little. (3) Not supported: distance between islands means little. (4) Weakly at most: nearness of whole islands is not reliable; check it in the original vectors. (5) Partly: five islands came back with another seed, a reasonable hint of five kinds, but count them with a clustering, not by eye. (6) No: different positions with the same islands is what t-SNE does; neither run is wrong.

    **c.** Report that the reviews fall into about five kinds, name them by reading reviews from each island, and give their sizes by counting reviews, not by measuring islands. Before reporting, cluster the original vectors and check the groups match the islands, and look at a sample from each. A new review cannot be placed on the existing map: t-SNE has no way to add a point. Assign it to the nearest cluster in the original vectors instead.

    **What earns the marks.** a (2): what is kept and what is not. b (3): at least five of six judged correctly with reasons. c (3): what to report and how to check it, and the answer about new points.

    **Common wrong turn.** Measuring island sizes or gaps on the map and reporting them as findings.

---

## Unusual rows { .section-label }

### Case 9 · Few cuts, very unusual <span class="week-badge">Week 11</span> { data-toc-label="Case 9 · Few cuts, very unusual" }

An insurer fits an isolation forest to 5,000 car-insurance claims, with `contamination=0.02`. For six claims, the average number of random cuts needed to isolate them:

| Claim | C1 | C2 | C3 | C4 | C5 | C6 |
|---|:--:|:--:|:--:|:--:|:--:|:--:|
| Average cuts | 11.8 | 4.1 | 12.6 | 6.3 | 12.1 | 9.0 |

One more claim, C7, looks ordinary in every column (car, driver, time, place, repair shop) except the amount, which is a hundred times the usual.

!!! abstract "Formulas you can use"
    Fewer cuts on average \( = \) more unusual · Rows flagged \( = \) contamination \( \times \) number of rows

<p class="step"><span class="level-badge level-recall">a · Recall · 2</span> How does an isolation forest score a row? What does <code>contamination</code> set?</p>

<p class="step"><span class="level-badge level-analyse">b · Analyse · 3</span> Rank the six claims from most to least unusual. How many of the 5,000 claims will be flagged? Where would you expect C7 to rank, and why?</p>

<p class="step"><span class="level-badge level-transfer">c · Transfer · 3</span> A manager says: "The model shows that 2% of our claims are fraud." Reply. Then say what you would add so that claims like C7 are caught.</p>

??? tip "Hint"
    Who chose the 2%?

??? success "A strong answer"
    **a.** It builds many random trees, each cutting the data on random columns at random values until every row is alone; a row isolated after few cuts, on average, is unusual. `contamination` is the share of rows you choose to flag: the strangest that share, whatever is there.

    **b.** Most to least unusual: C2 (4.1), C4 (6.3), C6 (9.0), C1 (11.8), C5 (12.1), C3 (12.6). Flagged: \(0.02 \times 5{,}000 = 100\) claims. C7 may rank surprisingly low: a cut on the amount isolates it quickly, but most cuts fall on the other columns, where it is ordinary, so its average number of cuts may not be small enough to put it in the top 100.

    **c.** No: 2% is the share **we asked** the forest to flag, not something it found, and unusual is not the same as fraudulent. The 100 flagged claims are a list to check; most may be honest but unusual (a rare car, a large accident). To catch claims like C7, add simple rules for values that are suspicious on their own, such as an amount far above what the same repair usually costs, next to the model.

    **What earns the marks.** a (2): the scoring and what `contamination` sets. b (3): the ranking, 100 flagged, and the reason C7 can slip through. c (3): the correction of the 2% claim, unusual is not fraud, and a rule for single extreme values.

    **Common wrong turn.** Reading the number of cuts as a probability of fraud.

### Case 10 · Look, then decide <span class="week-badge">Week 11</span> { data-toc-label="Case 10 · Look, then decide" }

A hospital records a monthly summary for each of its 2,400 bedside monitors: hours in use, alarms per day, battery health (%), and internal temperature (°C). An isolation forest flags these eight:

| # | Hours in use | Alarms per day | Battery health | Temperature | Note |
|:--:|:--:|:--:|:--:|:--:|---|
| 1 | 520 | 11 | 91% | 412 | |
| 2 | 0 | 0 | 98% | 21 | in the storeroom all month |
| 3 | 744 | 190 | 88% | 37 | intensive care, one very unstable patient |
| 4 | 410 | 9 | 250% | 36 | |
| 5 | 744 | 42 | 85% | 38 | intensive care, in use all month |
| 6 | 300 | 64 | 97% | 35 | in the nurses' training room, alarms set off on purpose |
| 7 | 480 | 12 | 90% | −40 | |
| 8 | 610 | 33 | 86% | 36 | three times its usual alarms since a software update |

<p class="step"><span class="level-badge level-recall">a · Recall · 2</span> Name the three kinds of unusual row, with what each one needs.</p>

<p class="step"><span class="level-badge level-analyse">b · Analyse · 3</span> Sort the eight into the three kinds. What share of the flags are data errors? Which row would capture a cluster of its own if you clustered the monitors?</p>

<p class="step"><span class="level-badge level-transfer">c · Transfer · 3</span> Someone proposes deleting every flagged row automatically each month. Design the checking routine instead, and say what it never does.</p>

??? tip "Hint"
    A temperature of −40 °C inside a working monitor is not a reading.

??? success "A strong answer"
    **a.** Real but rare: correct and unusual; keep it, perhaps treat it separately. A data problem: a value that cannot be true; fix it or flag it. A different process: rows that belong to another question (stored, used for training); set them aside for this analysis.

    **b.** Data problems: 1 (412 °C), 4 (250% battery), 7 (−40 °C, almost certainly a "sensor missing" code). Real but rare: 3 and 5 (intensive care), and 8, which is real and important: a possible fault after the update. Different process: 2 (in storage) and 6 (training). Errors: 3 of 8, **37.5%**. Row 1, at 412 °C, is so far from every other monitor that k-means would give it a cluster of its own.

    **c.** Rules first, for impossible values (temperature outside a working range, battery above 100%): send those to be fixed at the source. Then the forest, to rank everything else, and a person to look at the top of the list each month and sort it as above. Rows from storage and training are tagged and left out of the analysis; real but rare rows are kept; row 8 becomes a maintenance ticket. It never deletes a row on its own: of these eight, five are real, and one of them is the most useful finding in the table.

    **What earns the marks.** a (2): the three kinds and what each needs. b (3): a sensible sorting, 3 of 8, and row 1 as the cluster-capturing row. c (3): rules, model and person in order, what happens to each kind, and no automatic deletion.

    **Common wrong turn.** Calling every flagged row an error, or treating row 8 as noise.

---

## After this set { .section-label }

<div class="outcomes">
  <div class="outcome"><b>Mark yourself step by step.</b> If you lose marks mostly in <b>a</b>, reread the week. If mostly in <b>b</b>, redo the calculation with the formula sheet open. If mostly in <b>c</b>, practise arguing for a choice: without labels, the argument is the answer.</div>
  <div class="outcome"><b>Change one fact and answer again.</b> A different k, an unscaled column, a different contamination. Step c on the exam is exactly that.</div>
  <div class="outcome"><b>Try them on your own capstone.</b> If your data has groups or unusual rows, ask cases 3, 6 and 10 of it.</div>
</div>

**Next:** [Block 1 cases](block-1.md) · [Block 2 cases](block-2.md) · [formula sheet](formulas.md) · [the exam format](index.md)
