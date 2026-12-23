# Block 3 · Representation & Systems

<p class="block-sub">Weeks 9 to 14 · Data without answers, and a model outside the notebook</p>

For eight weeks every question came with an answer column. A booking was cancelled or it was not; a fare was a number you could check. That answer is what made a score possible, and every honest habit you built, from the split to the test set opened once, was a way of protecting it.

Most data in the world has no such column. A shop has customers but no list of "customer types". A photo archive has images but nobody has written down what is in them. This block is about finding structure that nobody labelled, and then about the last step every project needs: getting a model out of the notebook and into use.

<div class="roadmap-track">
  <div class="track-seg seg-1"><span class="track-weeks">Week 09</span><b>Cluster</b><br>Groups nobody labelled, and how to defend them</div>
  <div class="track-seg seg-2"><span class="track-weeks">Week 10</span><b>Compress</b><br>Many columns seen through a few</div>
  <div class="track-seg seg-3"><span class="track-weeks">Week 11</span><b>Explore a city</b><br>The same tools on messy, real listings</div>
  <div class="track-seg seg-4"><span class="track-weeks">Week 12</span><b>Ship</b><br>A model served, watched and explained</div>
  <div class="track-seg seg-project"><span class="track-weeks">Weeks 13–14</span><b>Project 3</b><br>Capstone studio and presentations</div>
</div>

## What changes without labels { .section-label }

Without an answer column there is no score to beat, so every choice has to be argued another way. Four questions run through the block.

<div class="grid cards" markdown>

-   :material-shape-outline:{ .lg .middle } **"Which groups exist?"**

    ---

    How many groups, by what measure of "close", and with which method. None of these has a right answer, and each one changes what you find. The argument for a choice is part of the result.

    **Week 09**

-   :material-arrow-collapse-all:{ .lg .middle } **"What do the columns really say?"**

    ---

    Hundreds of columns often carry a few ideas. Finding those few directions makes data visible, faster to work with, and sometimes easier to cluster.

    **Week 10**

-   :material-map-search-outline:{ .lg .middle } **"What does not fit?"**

    ---

    The cases that look like nothing else are often the most interesting ones: errors, fraud, or a kind of customer nobody planned for. Finding them is a job in itself.

    **Week 11**

-   :material-rocket-launch-outline:{ .lg .middle } **"Will it work outside the notebook?"**

    ---

    A model nobody can call is a result, not a tool. Saving it whole, serving it, and noticing when the world changes under it are the last steps.

    **Week 12**

</div>

## Simple data, on purpose { .section-label }

Each week works on its own dataset, chosen to make one idea easy to see. The deep work happens in your capstone; here the data is small enough that you can look at every result and say what it means.

| Week | Data | Size | Why this one |
|:--:|---|---|---|
| **09** | [Wholesale customers](https://archive.ics.uci.edu/dataset/292/wholesale+customers): what 440 clients of a food wholesaler spent in a year on six kinds of product | 440 × 6 | Small enough to name every cluster, skewed enough that scaling changes everything |
| **10** | [Fashion-MNIST](https://github.com/zalandoresearch/fashion-mnist): small grey images of clothing, ten types | 10,000 × 784 | A cluster of images can be *looked at*: you see at once whether it makes sense |
| **11** | [Inside Airbnb](https://insideairbnb.com/get-the-data/): listings in Athens, snapshot of 22 September 2026 | about 15,000 listings | Real, messy columns and a map to check every finding on |

Each week has one notebook, in the labs repository: you get it with tasks to complete, and the full solution is released after the session.

## Week by week { .section-label }

<div class="block-card" markdown>

<div class="block-head">
  <span class="block-num">3</span>
  <span class="block-label">Representation & Systems</span>
  <span class="block-weeks">Weeks 9 to 14</span>
</div>

<p class="block-sub">From "here is a label to predict" to "here is what the data holds, and here is a model anyone can use".</p>

<div class="week-row">
  <div class="week-num">09</div>
  <div class="week-body"><b><a href="week-09-clustering/">Cluster.</a></b> K-means step by step, and why scaling decides what "close" means. Choosing the number of groups with the silhouette and with stability, naming the segments, and why clusters are not classes. Hierarchical clustering and DBSCAN, briefly.</div>
</div>

<div class="week-row">
  <div class="week-num">10</div>
  <div class="week-body"><b><a href="week-10-dimensionality-reduction/">Compress.</a></b> Principal component analysis: directions of most variance, how many to keep, and an image rebuilt from a few components. Clusters of clothing you can look at, and a t-SNE map read without being fooled.</div>
</div>

<div class="week-row">
  <div class="week-num">11</div>
  <div class="week-body"><b><a href="week-11-unlabeled-data/">Explore a city.</a></b> Athens listings without a target: what kinds of places exist, drawn on a map, and which listings look like nothing else, found with isolation forest and checked one by one.</div>
</div>

<div class="week-row">
  <div class="week-num">12</div>
  <div class="week-body"><b><a href="week-12-ml-systems/">Ship.</a></b> A whole pipeline saved and served behind a small app, watched for drift once it is in use, one prediction explained, and a model card to go with it. Applied to your capstone.</div>
</div>

<div class="week-row">
  <div class="week-num">13</div>
  <div class="week-body"><b><a href="week-13-capstone-studio/">Studio.</a></b> Working sessions on the capstone, with short reviews of each team's progress.</div>
</div>

<div class="week-row">
  <div class="week-num">14</div>
  <div class="week-body"><b><a href="week-14-synthesis/">Present.</a></b> Capstone presentations, and a review of the exam question bank.</div>
</div>

<div class="block-project" markdown>
**Project 3 · Capstone.** Your own problem, end to end, presented in Week 14. The brief will be published during the block.
</div>

</div>
