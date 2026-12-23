# Week 10 · Dimensionality reduction

!!! abstract "At a glance"
    **Block:** 3 · Representation & Systems
    **The question:** *"What do the columns really say?"*
    **Before class:** sections 1 to 4 of this page, about twenty minutes
    **In class:** the Week 10 lab, on 10,000 pictures of clothing

## The notebook

<div class="grid cards" markdown>

-   :material-tshirt-crew-outline:{ .lg .middle } **Week 10 lab** · seeing many columns through a few

    ---

    10,000 small pictures of clothing, 784 pixels each. Find how few numbers a picture really needs, rebuild pictures from them, cluster them, and draw all of them on one map with a picture at each cluster's centre.

    [:octicons-arrow-right-24: `block-3-unsupervised/week-10-pca-lab.ipynb`](https://github.com/evisp/ml-course-labs/blob/main/block-3-unsupervised/week-10-pca-lab.ipynb)

</div>

Get the data once, from the root of the labs repository: `python data/download.py --fashion`. The full solution is released after the session.

## Why this matters

> Most columns repeat each other. Find what they repeat, and you can keep that instead.

A picture of a shoe is 784 numbers, but nobody would describe it with 784 numbers. They would say it is a low, dark sneaker, and that already says most of what matters. The same happens in tables: last week, clients who spent a lot on milk also spent a lot on grocery and on detergents. Three columns, close to one idea.

Dimensionality reduction finds those few ideas. That makes data you can **look at** (two numbers per row fit on a page), data that is **faster to work with** (fifty numbers instead of 784), and sometimes data that is **cleaner**, because what is dropped is mostly detail and noise. This week is about principal component analysis, the method behind most of it, and about t-SNE, a way of drawing data that is useful as long as you know what not to read into it.

## This week at a glance

```mermaid
flowchart LR
    A["<b>Many columns</b><br/>a few ideas · §1"] --> B["<b>PCA</b><br/>directions of<br/>most spread · §2"]
    B --> C["<b>How many?</b><br/>variance kept · §3"]
    C --> D["<b>Read them</b><br/>a component is<br/>a picture · §4"]
    D --> E["<b>Rebuild</b><br/>from a few numbers · §5"]
    E --> F["<b>Draw</b><br/>PCA and t-SNE maps · §6"]
    F --> G["<b>Reduce, then cluster</b><br/>§7"]
```

## Learning outcomes

By the end of this week you can:

- explain why many columns often carry only a few ideas, with an example from a table and from pictures
- describe what PCA finds, and when the columns must be standardised first
- choose a number of components from the variance they keep, and from the job they are for
- read a component as a pattern over the original columns
- rebuild data from a few components, and say what is lost
- read a t-SNE map without trusting the sizes and distances on it
- decide whether reducing before clustering or modelling is worth it

## 1. Many columns, a few ideas { .section-label }

A picture of 28 by 28 pixels is a row of 784 numbers, one brightness value per pixel. Seen as a table, the 10,000 pictures in the lab have 784 columns. But neighbouring pixels nearly always move together: where one pixel of a sleeve is dark, the next one is too. And whole regions move together: a picture with a dark top half is almost always a top, a picture with a dark strip along the bottom is almost always a shoe.

When columns move together, they are not 784 separate pieces of information. They are a handful of **patterns**, each spread over many columns, plus some detail. Dimensionality reduction looks for those patterns and describes each row by how much of each it contains.

The same holds for ordinary tables. Spending on milk, grocery and detergents rises and falls together across the wholesale clients; height, weight and shoe size rise and fall together across people. In each case a few numbers describe most of the differences between rows.

## 2. What PCA does { .section-label }

**Principal component analysis** finds the direction along which the rows are most spread out. Then, among the directions at right angles to the first, it finds the one with the most remaining spread, and so on. Each direction is a **component**. Every row gets a **score** on each component: how far along that direction it lies.

![A cloud of points from two related measurements, the two directions PCA finds through it, and the same points kept as one number each along the first direction](../assets/images/04-representation-systems/w10-pca-idea-light.svg#only-light)
![A cloud of points from two related measurements, the two directions PCA finds through it, and the same points kept as one number each along the first direction](../assets/images/04-representation-systems/w10-pca-idea-dark.svg#only-dark)

With two columns there are only two directions, and you can see them. With 784 there are 784, but the idea does not change: the first few directions carry most of the spread, and describing each row by its scores on those few keeps most of what makes the rows different.

In practice, for each row \(x\):

\[
z = W\,(x - \bar{x}) \qquad\text{and back again}\qquad \hat{x} = \bar{x} + W^{\top} z
\]

where \(\bar{x}\) is the average row and the rows of \(W\) are the components. The first formula turns 784 numbers into a few scores; the second turns the scores back into an approximate row.

Two rules, the same as for every learned step in Block 1:

- **Scale first when columns are in different units.** PCA looks for spread, so a column in thousands of euros would decide every direction on its own. Standardise each column first. Pixels are all on the same 0 to 1 scale, so the pictures are used as they are.
- **Fit on training rows only.** The average row and the components are learned from data. Fit them once, then use `transform` on anything new.

## 3. How many components? { .section-label }

Each component keeps a share of the total spread: its **explained variance ratio**. Adding the shares one component at a time shows how much a few of them keep.

![Cumulative share of variance kept by the first components of Fashion-MNIST: half with 3, 80% with 24, 90% with 83 and 95% with 183](../assets/images/04-representation-systems/w10-variance-light.svg#only-light)
![Cumulative share of variance kept by the first components of Fashion-MNIST: half with 3, 80% with 24, 90% with 83 and 95% with 183](../assets/images/04-representation-systems/w10-variance-dark.svg#only-dark)

**In the lab:** 3 components keep half of what makes the 10,000 pictures differ, 24 keep 80%, 83 keep 90%, and 183 keep 95%. The remaining 600 components together hold 5%: edges, textures, logos and noise.

There is no single right number. It depends on the job:

| The job | How many | Why |
|---|---|---|
| Draw the data | 2 | a page has two dimensions; accept that much is lost |
| Cluster, or search for similar rows | enough for 80 to 90% | distances stay nearly the same, at a fraction of the cost |
| Rebuild the rows faithfully | 95% or more | detail lives in the later components |
| Feed a model | choose on validation | like any other setting: try a few values and compare |

## 4. A component is a picture { .section-label }

A component is a list of weights, one per original column. For pictures, that list can be drawn as a picture: each pixel coloured by its weight.

![The average Fashion-MNIST picture and its first six principal components, drawn as pictures with positive weights in terracotta and negative weights in slate](../assets/images/04-representation-systems/w10-components-light.svg#only-light)
![The average Fashion-MNIST picture and its first six principal components, drawn as pictures with positive weights in terracotta and negative weights in slate](../assets/images/04-representation-systems/w10-components-dark.svg#only-dark)

Read them as patterns that a picture can have more or less of. The first component is high wherever a large garment fills the upper part of the frame, so it separates tops and coats from shoes and sandals, which leave the top of the frame empty. The second contrasts the outer sides of the frame with a narrow middle: wide shapes such as bags against narrow ones such as trousers. Later components pick out sleeves, heels, handles and edges.

For a table, the same reading works on the weights (the *loadings*): a component with large weights on milk, grocery and detergents, and small ones elsewhere, is a "shop-like buying" pattern.

Two warnings. The **sign** of a component is arbitrary: flipping every weight describes the same direction, so "high" and "low" can swap between runs. And a component is a **mix** of all the original columns, so it rarely has a clean name beyond the first two or three.

## 5. Rebuilding from a few numbers { .section-label }

Keeping only the first \(k\) scores of each row and turning them back into the original columns shows exactly what those \(k\) numbers hold.

![Six pictures of clothing rebuilt from 2, 10, 50 and 150 numbers, with the error of each](../assets/images/04-representation-systems/w10-rebuild-light.svg#only-light)
![Six pictures of clothing rebuilt from 2, 10, 50 and 150 numbers, with the error of each](../assets/images/04-representation-systems/w10-rebuild-dark.svg#only-dark)

**In the lab:** the average squared error per pixel falls from 0.046 with 2 numbers to 0.024 with 10, 0.012 with 50 and 0.005 with 150. Two numbers give a blurred "typical garment of this kind"; 150 are hard to tell from the original.

Rebuilding has uses of its own:

- **Compression:** store 50 numbers per picture instead of 784, and rebuild when needed.
- **Removing noise:** the dropped components hold most of the random speckle, so a rebuilt picture is often cleaner than the original.
- **Finding the unusual:** a row that PCA rebuilds badly does not follow the patterns of the others. That is one of the methods in Week 11.

## 6. Drawing the data: PCA and t-SNE { .section-label }

The simplest map of many columns is the first two PCA scores of each row. It is honest (distances on it are real distances along those two directions) but it keeps only the two directions of most spread, here less than half of the variance, so groups that differ in other directions pile on top of each other.

**t-SNE** draws a different kind of map. It places the rows on the page so that each row's **nearest neighbours** in the full data stay near it, and it does not try to keep anything else. Groups of similar rows come out as clear islands.

![The same ten clusters of clothing pictures drawn on the first two principal components and on a t-SNE map, with the most typical picture of each cluster at its centre](../assets/images/04-representation-systems/w10-maps-light.svg#only-light)
![The same ten clusters of clothing pictures drawn on the first two principal components and on a t-SNE map, with the most typical picture of each cluster at its centre](../assets/images/04-representation-systems/w10-maps-dark.svg#only-dark)

The price is that a t-SNE map is easy to over-read. Three rules:

<div class="outcomes">
  <div class="outcome"><b>Closeness can be trusted.</b> Rows near each other on the map were near each other in the data.</div>
  <div class="outcome"><b>Sizes and gaps cannot.</b> A large island is not a more varied group, and two islands far apart are not necessarily very different. t-SNE stretches the page to keep neighbours together.</div>
  <div class="outcome"><b>It is a picture, not a model.</b> Another seed or another <code>perplexity</code> (roughly, how many neighbours each row cares about) moves the islands around, and a new row cannot be placed on an existing map. Use it to look, never to measure or to feed a model.</div>
</div>

UMAP, which you will meet in many tools, works on the same idea and follows the same rules.

## 7. Reduce, then cluster { .section-label }

Reduction is often a first step for something else. In the lab, k-means with 10 clusters runs on each picture's first 50 scores instead of its 784 pixels.

**In the lab:**

- The clusters found on 50 scores and on 784 pixels agree at an adjusted Rand index of **0.97**: practically the same clusters, in **0.2 seconds instead of 5**.
- The clusters group by how a picture **looks**: tops split by brightness and sleeve length, and one cluster gathers pale things of every kind (white sandals, white sneakers, pale bags, white tops).
- Against the labels kept aside, agreement is **0.35**. Shirts and pullovers mix, half the dresses join the trousers, bags and ankle boots split in two. As in Week 9, the labels are one way of sorting; the clusters are another.

When reducing first is worth it, and when it is not:

| Before | Usually | Why |
|---|---|---|
| Clustering or nearest neighbours | worth it | distances on many columns are slow and noisy; a few components keep what matters |
| Linear or logistic regression on many correlated columns | sometimes | it removes the redundancy, but ridge regression often does the same job and keeps the columns readable |
| Trees, forests, boosting | rarely | they choose their own columns, and components are harder to explain than the originals |
| Anything | fit it on training rows, choose \(k\) on validation | it is a learned step like any other |

## In the lab

| Section | What to look for |
|---|---|
| 2 · How much do a few directions keep? | how many components keep 80%, 90% and 95% |
| 3 · What a direction looks like | what the first two components separate |
| 4 · Rebuild a picture | which garments survive 10 numbers, and what is lost |
| 5 · Clusters of clothing | a name for every cluster, and the one that groups by brightness |
| 6 · Two maps | which clusters t-SNE separates that PCA leaves on top of each other, and which cluster falls apart |
| 7 · Clusters against the labels | which garments mix, and why those |
| 8 · Does reducing first help? | the agreement and the time, side by side |

## Check yourself

??? question "1 · A table has income in euros, age in years and number of children. You run PCA without scaling. What will the first component be?"
    Almost exactly income. Its spread, in euros, is millions of times larger than the others', so the direction of most spread is the income axis. Standardise each column first, unless income is meant to dominate.

??? question "2 · 12 components keep 92% of the variance of a 300-column table. A colleague concludes that the other 288 columns are useless. Is that right?"
    No. The 12 components are mixes of all 300 columns, so every column still contributes. What the result says is that the 300 columns carry about 12 independent patterns. Also, variance is not the same as usefulness: a small component can still be exactly what predicts the target.

??? question "3 · On a t-SNE map, cluster A's island is three times larger than cluster B's, and far from everything else. What can you conclude?"
    Very little from the size and the distance: t-SNE does not keep either. You can conclude that A's rows are near each other in the data, and that A's nearest neighbours are mostly other A rows. To compare spread or distance between clusters, measure them in the original or the PCA space.

??? question "4 · A picture is rebuilt from 50 components with an error ten times the average. What does that suggest?"
    It does not follow the patterns of the other pictures: an unusual garment, a badly cropped photo, or a picture that is not clothing at all. A large rebuild error is one way of finding the unusual, which is next week's topic.

??? question "5 · You want to cluster new pictures every day with the same clusters. What do you fit once, and what do you run each day?"
    Fit the PCA (average and components) and the k-means centres once, on the original pictures. Each day, `transform` the new pictures with the same PCA and `predict` their nearest centre. Refitting every day would give clusters that change meaning from one day to the next.

## Summary

- Many columns often carry only a few patterns. Dimensionality reduction describes each row by how much of each pattern it has.
- PCA finds the directions of most spread, one after another, at right angles. Standardise columns in different units first; fit on training rows only.
- The share of variance kept guides how many components to use, but the job decides: two to draw, enough for 80 to 90% to cluster, more to rebuild faithfully.
- A component is a pattern over the original columns. For pictures you can draw it.
- Rebuilding from a few components shows what they hold, removes noise, and exposes rows that do not fit.
- A t-SNE map keeps neighbours together and nothing else. Trust closeness; ignore sizes and gaps.
- Reducing first makes distance-based methods faster, and often no worse.

**Next:** [Week 11 · Unlabeled data in a real city](week-11-unlabeled-data.md): Athens listings, the same tools on messy data, and the listings that look like nothing else.

## Resources

- [scikit-learn: PCA](https://scikit-learn.org/stable/modules/decomposition.html#pca) and [t-SNE](https://scikit-learn.org/stable/modules/manifold.html#t-sne)
- [How to use t-SNE effectively](https://distill.pub/2016/misread-tsne/), an interactive article on reading t-SNE maps
- [How linear models work § 3](../03-models-optimization/linear-models.md#3-ridge-lasso-and-regularisation): ridge regression, the other answer to correlated columns
- Data: Xiao, Rasul and Vollgraf (2017), [Fashion-MNIST](https://github.com/zalandoresearch/fashion-mnist), MIT licence
