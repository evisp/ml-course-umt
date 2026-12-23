# Week 09 · Clustering

!!! abstract "At a glance"
    **Block:** 3 · Representation & Systems
    **The question:** *"Which groups exist?"*
    **Before class:** sections 1 to 3 of this page, about twenty minutes
    **In class:** the Week 09 lab, on the clients of a food wholesaler

## The notebook

<div class="grid cards" markdown>

-   :material-account-group-outline:{ .lg .middle } **Week 09 lab** · clustering customers

    ---

    440 clients of a Portuguese food wholesaler and what they spent in a year on six kinds of product. Scale them, choose a number of groups, name the segments, and check them against a label you kept hidden.

    [:octicons-arrow-right-24: `block-3-unsupervised/week-09-clustering-lab.ipynb`](https://github.com/evisp/ml-course-labs/blob/main/block-3-unsupervised/week-09-clustering-lab.ipynb)

</div>

Get the data once, from the root of the labs repository: `python data/download.py --wholesale`. The full solution is released after the session.

## Why this matters

> A segmentation is a decision about the data, not a fact found in it.

Until now every question came with an answer column, and every choice could be settled by a score on data the model had not seen. Clustering has no answer column. Nobody wrote down which customers belong together, so there is nothing to score against.

That does not make clustering vague. It makes it a different kind of work. Every choice (what "close" means, how many groups, which method) changes what you find, and each one has to be argued from the data and from what the groups are for. This week is about making those choices on purpose, and saying why.

## This week at a glance

```mermaid
flowchart LR
    A["<b>What it is for</b><br/>segment, explore,<br/>summarise · §1"] --> B["<b>What close means</b><br/>distance and scaling · §2"]
    B --> C["<b>K-means</b><br/>assign, move, repeat · §3"]
    C --> D["<b>How many?</b><br/>silhouette, stability,<br/>and a decision · §4"]
    D --> E["<b>Name and check</b><br/>profiles, and why clusters<br/>are not classes · §5"]
    E --> F["<b>Other methods</b><br/>hierarchical, DBSCAN · §6"]
```

## Learning outcomes

By the end of this week you can:

- say what a clustering is for before running one, and what would make it useful
- explain why scaling decides the result, and choose a scaling on purpose
- run k-means step by step by hand, and say what it minimises
- choose a number of groups with the silhouette and with stability, and defend a choice that neither of them makes
- name a cluster from its profile, and explain why clusters and classes are different things
- say when hierarchical clustering or DBSCAN is the better tool

## 1. What clustering is for { .section-label }

A clustering puts each row into a group, so that rows in the same group are similar and rows in different groups are not. It is used for three kinds of job:

<div class="outcomes">
  <div class="outcome"><b>Segment.</b> Treat each group differently: a different offer, a different price, a different visit schedule. The groups have to be few, large enough to act on, and easy to describe.</div>
  <div class="outcome"><b>Explore.</b> Find out what kinds of rows a dataset holds before deciding what to ask of it. The groups are a starting point for questions, not an answer.</div>
  <div class="outcome"><b>Summarise.</b> Replace many rows by a few typical ones, or add a group number as a feature for a later model.</div>
</div>

The job decides what a good clustering is. A segmentation for a sales team must be **useful** (each group suggests a different action), **stable** (rerun it on next year's data and get the same groups), and **nameable** (someone can say in one sentence what a group is). None of these is a score you can maximise, and that is the main difference from everything in Blocks 1 and 2.

**In the lab:** a wholesaler with 440 clients asks "what kinds of clients do we have?". The data comes with each client's channel (hotel, restaurant or café, against retail) and region, and we put both aside. A segmentation should find structure nobody wrote down, and we use the channel only at the end, as a check.

## 2. "Close" is a choice { .section-label }

Almost every clustering method starts from a distance between two rows. The usual one is the straight-line distance:

\[
d(x, y) = \sqrt{(x_1 - y_1)^2 + (x_2 - y_2)^2 + \dots}
\]

Each column adds its squared difference, in its own units. So a column measured in thousands outweighs a column measured in single digits, whatever either of them means.

![The same 90 customers clustered on raw numbers, where spending decides every distance, and on scaled numbers, where the three real groups appear](../assets/images/04-representation-systems/w09-scaling-light.svg#only-light)
![The same 90 customers clustered on raw numbers, where spending decides every distance, and on scaled numbers, where the three real groups appear](../assets/images/04-representation-systems/w09-scaling-dark.svg#only-dark)

Two transformations matter most:

- **Standardising** each column (subtract its mean, divide by its standard deviation) makes every column count equally.
- **Taking the logarithm** first, for columns with long right tails such as money and counts, turns "how many units more" into "how many times more". Without it, a handful of very large rows sit so far from everyone else that the method spends its groups on them.

**In the lab:** the wholesaler's spending is heavily skewed, with medians far below the means. K-means with four groups gives very different answers on three versions of the same table:

| Table | Cluster sizes | What the clusters are about |
|---|---|---|
| Raw spending | 276 · 95 · 58 · 11 | how much a client spends, dominated by fresh food |
| Standardised | 316 · 110 · 10 · 4 | a few giant clients, and everyone else |
| Log, then standardised | 132 · 129 · 118 · 61 | what kind of products a client buys |

None of these is wrong. They answer different questions, and only the last one answers the question the sales team asked.

## 3. K-means { .section-label }

K-means looks for `k` groups, each described by its centre: the average of its rows. It repeats two steps until nothing changes.

![K-means in four panels: three centres placed at random, each point assigned to its nearest centre, each centre moved to the mean of its points, and the result after the steps are repeated](../assets/images/04-representation-systems/w09-kmeans-steps-light.svg#only-light)
![K-means in four panels: three centres placed at random, each point assigned to its nearest centre, each centre moved to the mean of its points, and the result after the steps are repeated](../assets/images/04-representation-systems/w09-kmeans-steps-dark.svg#only-dark)

1. **Assign:** each row goes to its nearest centre.
2. **Move:** each centre moves to the average of the rows assigned to it.

Each step lowers the **inertia**, the total squared distance from every row to its centre, so the process always stops. But it can stop at a poor answer if it started badly, so k-means is run several times from different random starts and the run with the lowest inertia is kept (`n_init` in scikit-learn).

Three things k-means assumes, which you should check against your data:

- **You choose `k`.** It will find exactly as many groups as you ask for, whether or not they exist.
- **Groups are round and of similar spread.** It draws straight borders halfway between centres.
- **Every row belongs somewhere.** There is no "none of the above".

A new row is assigned to its nearest centre. The scaler and the centres are learned from data, so they are fitted once, on the rows you clustered, and reused, exactly like a pipeline in Block 1.

## 4. How many groups? { .section-label }

Without labels there is no validation score, but there are guides.

**Inertia** always falls as `k` grows. Plotted against `k`, it sometimes bends sharply at one point, the *elbow*. On real data it often curves smoothly, and the elbow is in the eye of the reader.

**The silhouette** asks, for each row, whether it sits closer to its own group than to the next one. With *a* the row's average distance to the other rows of its group and *b* its average distance to the rows of the nearest other group, its silhouette is

\[
s = \frac{b - a}{\max(a, b)}
\]

It is near 1 when the row is well inside its group, near 0 on a border, and negative when the row is closer to another group. The silhouette of a clustering is the average over all rows.

**Stability** asks whether you would get the same groups again. Cluster a bootstrap sample of the rows, assign every row to the new clusters, and compare with the original assignment using the **adjusted Rand index**: 1 for identical groups, 0 for no better than chance. Average over many resamples.

![The silhouette of one point drawn as distances to its own group and to the nearest other group, and silhouette and stability for the wholesale clients for k from 2 to 8](../assets/images/04-representation-systems/w09-choose-k-light.svg#only-light)
![The silhouette of one point drawn as distances to its own group and to the nearest other group, and silhouette and stability for the wholesale clients for k from 2 to 8](../assets/images/04-representation-systems/w09-choose-k-dark.svg#only-dark)

**In the lab:** on the wholesale clients both guides prefer two groups. The silhouette is 0.29 at `k = 2` and about 0.19 from `k = 4` on; stability falls from 0.90 to 0.53. And the standardised table without the log scores a much **higher** silhouette, 0.57, because it separates a few giants from everyone else. Well separated, and useless.

So the number of groups is a **decision**. Two groups is the safest answer and tells the sales team what they already know: some clients are shops and some are kitchens. Four groups gives more to act on, each holds more than 60 clients, and each can be named, at the cost of softer borders. Either can be defended; what cannot be defended is a number with no argument behind it.

!!! tip "What a good argument for `k` sounds like"
    "We chose four because two only separates shops from kitchens, which the team already knows; every one of the four groups has at least 60 clients and a name; and the four kinds of client come back when we resample, even though borderline clients change group."

## 5. Name it, then check it { .section-label }

A cluster is only useful once someone can say what it is. Describe each group by its **profile**: the median of each column inside the group, compared with the median of all rows.

**In the lab:** the four segments, as multiples of the typical client's spending.

| Spending on | **1** · small kitchens | **2** · big fresh-food kitchens | **3** · all-round shops | **4** · shops without a fresh counter |
|---|:--:|:--:|:--:|:--:|
| Fresh | ×0.9 | ×2.0 | ×0.9 | ×0.1 |
| Milk | ×0.3 | ×0.9 | ×2.3 | ×1.9 |
| Grocery | ×0.4 | ×0.7 | ×2.6 | ×2.2 |
| Frozen | ×0.9 | ×2.8 | ×0.9 | ×0.2 |
| Detergents and paper | ×0.3 | ×0.6 | ×5.7 | ×5.5 |
| Delicatessen | ×0.5 | ×1.5 | ×1.7 | ×0.3 |
| **Clients** | 132 | 129 | 118 | 61 |

Read a column as "what makes this group different". Segment 4 spends five times the typical amount on detergents and paper but almost nothing on fresh or frozen food: shops with no fresh counter. The name comes from the numbers, and someone who knows the business should agree with it.

### Clusters are not classes

Now take out the label that was kept aside. Segments 1 and 2 are 99% and 95% hotels, restaurants and cafés; segments 3 and 4 are 80% and 66% retail. The adjusted Rand index between the clusters and the channel is **0.51** for two clusters and **0.28** for four.

It is tempting to read that as "four clusters are worse". They are not. The channel is one way someone chose to group these clients; it is not the truth the clustering failed to find. The four segments split each channel by how much and what kind of food clients buy, which is precisely the information the channel does not carry. A label you held back is a useful **sanity check**: if the clusters had nothing to do with it, you would want to know why. It is not a target.

## 6. Other methods { .section-label }

K-means is the default, not the only tool. Two others are worth knowing well enough to recognise when they fit better.

**Hierarchical clustering** starts with every row on its own and merges the two closest groups, again and again, until one group is left. The result is a tree, the **dendrogram**; cutting it at a height gives a clustering, and the tree shows how the groups would merge if you asked for fewer. *Ward* linkage merges the pair that increases the within-group spread least, and behaves much like k-means.

**DBSCAN** grows groups from dense regions. A row with at least `min_samples` neighbours within a distance `eps` is in the middle of a group; groups grow through such rows, and rows that are not near any group are labelled **noise**. It finds the number of groups itself, follows any shape, and does not force every row into a group, but `eps` must suit the data, and groups of very different density defeat it.

![K-means, Ward and DBSCAN on round groups where one is spread out, and on two curved shapes](../assets/images/04-representation-systems/w09-methods-light.svg#only-light)
![K-means, Ward and DBSCAN on round groups where one is spread out, and on two curved shapes](../assets/images/04-representation-systems/w09-methods-dark.svg#only-dark)

| | K-means | Hierarchical (Ward) | DBSCAN |
|---|---|---|---|
| Number of groups | you choose `k` | you choose where to cut | found from `eps` and `min_samples` |
| Shape of groups | round, similar spread | round, similar spread | any shape |
| Every row in a group? | yes | yes | no: sparse rows are noise |
| A new row | nearest centre | not directly | not directly |
| Good for | segments to act on | seeing how groups nest | dense shapes, finding outliers |

**In the lab:** Ward with four groups agrees only partly with k-means (adjusted Rand index 0.40), so the borders between segments are soft. DBSCAN, depending on `eps`, finds one large group and calls 124 clients noise, or three groups and calls more than half of the clients noise. The clients form one continuous cloud, not separate islands, which is exactly the case where DBSCAN has nothing to find.

## In the lab

| Section | What to look for |
|---|---|
| 2 · Scaling | how the cluster sizes change between the raw, scaled and log tables, and why |
| 3 · How many groups? | where the silhouette is highest, and why the table without the log scores higher for worse groups |
| 4 · Stability | how quickly agreement falls as `k` grows |
| 5 · Name the segments | a name for each segment that a salesperson would understand, with one line of evidence |
| 6 · Clusters are not classes | which segments follow the channel, and which mix it |
| 7 · Other methods | how far Ward agrees with k-means, and why DBSCAN finds so little |

## Check yourself

??? question "1 · A colleague clusters customers on age, in years, and yearly income, in euros, without scaling. What will the clusters be about?"
    Almost entirely income. Incomes differ by thousands, ages by tens, so income decides every distance and age barely counts. Standardise both, and think about a log for income, before clustering, or say explicitly that income is meant to dominate.

??? question "2 · The silhouette is 0.62 for two clusters, but one cluster holds 5 customers and the other 1,995. Would you report this clustering?"
    Not as a segmentation. The silhouette is high because five extreme customers sit far from everyone else, which is well separated and tells you nothing about the other 1,995. Report the five as outliers worth a look, transform the data (often a log), and cluster again.

??? question "3 · Stability at four groups is 0.53. What does that mean for the segment names, and for one customer near a border?"
    The four kinds of customer are real enough to name: the profiles stay similar from resample to resample. But the borders move, so a customer near one may land in a different segment next time. Treat segment membership of borderline customers as uncertain, and do not build anything that depends on a single customer's segment never changing.

??? question "4 · Your clusters agree with the customers' region at an adjusted Rand index of 0.05. Is the clustering wrong?"
    Not on that evidence. It says customers buy in much the same way whatever their region, which may be the finding. A clustering is wrong if it is unstable, unnameable or useless for its job, not because it disagrees with a label nobody asked it to reproduce.

??? question "5 · A new client arrives with one year of purchases. How do you give them a segment?"
    Apply the same log, the same scaler and the same k-means centres that were fitted on the original clients, and assign the client to the nearest centre (`predict`). Nothing is refitted on the new client: the scaler and the centres are learned steps, like any other in a pipeline.

## Summary

- Clustering groups rows without an answer column, so every choice must be argued from the data and the job the groups are for.
- Distance is computed in the units you give it. Scaling, and often a log, decide what "close" means.
- K-means assigns each row to its nearest centre, moves each centre to the mean of its rows, and repeats. Run it from several starts.
- The silhouette and stability guide the choice of `k`. They do not make it: the number of groups is a decision you defend.
- Name every cluster from its profile. Use a label you held back as a check, never as a target.
- Hierarchical clustering shows how groups nest; DBSCAN follows dense shapes and leaves sparse rows out.

**Next:** [Week 10 · Dimensionality reduction](week-10-dimensionality-reduction.md): seeing many columns through a few, on images of clothing you can look at.

## Resources

- [scikit-learn: clustering](https://scikit-learn.org/stable/modules/clustering.html), with a comparison of methods on different shapes
- [Silhouette analysis for choosing k](https://scikit-learn.org/stable/auto_examples/cluster/plot_kmeans_silhouette_analysis.html)
- [Adjusted Rand index](https://scikit-learn.org/stable/modules/clustering.html#rand-index)
- Data: Cardoso (2013), [Wholesale customers](https://archive.ics.uci.edu/dataset/292/wholesale+customers), UCI Machine Learning Repository, CC BY 4.0
