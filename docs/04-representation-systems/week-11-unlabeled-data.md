# Week 11 · Unlabeled data in a real city

!!! abstract "At a glance"
    **Block:** 3 · Representation & Systems
    **The question:** *"What does not fit?"*
    **Before class:** sections 1, 4 and 5 of this page, about twenty minutes
    **In class:** the Week 11 lab, on every Airbnb listing in Athens

## The notebook

<div class="grid cards" markdown>

-   :material-map-marker-radius-outline:{ .lg .middle } **Week 11 lab** · Athens without a target

    ---

    About 14,000 listings with a price, from the Inside Airbnb snapshot of 22 September 2026. Find the kinds of listing the city has, put them on the map, then find the listings that look like nothing else and decide, one by one, what they are.

    [:octicons-arrow-right-24: `block-3-unsupervised/week-11-athens-lab.ipynb`](https://github.com/evisp/ml-course-labs/blob/main/block-3-unsupervised/week-11-athens-lab.ipynb)

</div>

Get the data once, from the root of the labs repository: `python data/download.py --athens`. It comes straight from Inside Airbnb, who ask that their data is not republished, so it is never committed. The full solution is released after the session.

## Why this matters

> On real data, the most interesting rows are often the ones that do not fit, and the most dangerous ones too.

Weeks 9 and 10 used small, tidy data on purpose, so every result could be seen. Real tables are typed in by people. A host writes "50 bedrooms" for a hotel room, sets a price of €45,000 to block a calendar, or uses a holiday platform to let a room for a whole semester. None of these is labelled, and all of them change what a clustering finds.

This week puts the two halves of unsupervised learning together on one messy table: first **describing** the data (what kinds of rows are there?), then **finding the exceptions** (which rows are unlike all the others?). The second half is a job in its own right: finding fraud, faults, errors and rare cases is one of the most common uses of machine learning without labels.

## This week at a glance

```mermaid
flowchart LR
    A["<b>A real table</b><br/>typed in by people · §1"] --> B["<b>What alike means</b><br/>choose the columns · §2"]
    B --> C["<b>Kinds of rows</b><br/>clusters, profiles,<br/>a map · §3"]
    C --> D["<b>Kinds of unusual</b><br/>errors, rare cases,<br/>other businesses · §4"]
    D --> E["<b>Isolation forest</b><br/>few cuts = unusual · §5"]
    E --> F["<b>Look, then decide</b><br/>rules, models,<br/>and a person · §6"]
```

## Learning outcomes

By the end of this week you can:

- choose the columns that define "alike" for a stated purpose, and say what that choice leaves out
- explain why a few extreme rows can bend a clustering, and what to do about them
- describe the kinds of rows in a table from cluster profiles, and check them on a map
- name three different kinds of "unusual" row, and why they need different responses
- explain how an isolation forest scores a row, and what `contamination` sets
- combine simple rules, a model and a person's judgement into one way of checking a table

## 1. A real table { .section-label }

Each Inside Airbnb snapshot lists what Airbnb shows publicly about every listing in a city: what it is, where it is, how it is rented, its price, its reviews and its calendar. For Athens on 22 September 2026 that is 15,134 listings, of which 14,214 have a price because they could be booked that day.

**In the lab:** a typical listing is a whole flat for four guests at about €110 a night, open most of the year, run by a host with six listings. The extremes are where the work is: prices from €13 to over €45,000 a night, minimum stays of a full year, one host with 227 listings, and a hotel "single room" recorded with 50 bedrooms and 50 bathrooms.

Nothing in the table says which of these are mistakes. That is the situation this week is about.

## 2. What "alike" means is a choice { .section-label }

Last week every pixel was the same kind of number. In a real table, choosing the columns **is** choosing what similarity means, so start from the purpose.

**In the lab:** the purpose is to understand how listings are run, so each one is described by ten columns in three groups:

| What it is | How it is rented | How busy it is |
|---|---|---|
| price, guests, bedrooms, bathrooms, number of amenities | minimum stay, days open in the next year, how many listings the host runs | number of reviews, nights booked in the last year |

Location is left out on purpose, so that the kinds can be found first and **then** placed on the map. Money and counts get a log, as in Week 9, and the few missing values are filled with the column's median before standardising. With other columns (location, say, or the words in the description) the same city would split another way, and neither split would be wrong.

## 3. Kinds of listing { .section-label }

**In the lab:** k-means on the ten columns gives a silhouette of about 0.16 for every number of groups from 2 to 8. That is low, and it is the honest answer: Athens listings do not fall into separate groups, they form one large cloud with denser regions. Any segmentation draws borders through it.

A second warning appears from five groups on: k-means spends a whole cluster on **one listing**, the hotel room with 50 bedrooms. A few extreme rows can bend a clustering, because they are so far from everything that giving them a centre of their own lowers the inertia more than anything else. Either find and handle them first, or keep `k` low enough that they cannot capture a cluster.

With four groups, the segments read like this (medians):

| | Quiet listings of big operators | Busy, well-run flats | Occasional hosts | Large homes |
|---|:--:|:--:|:--:|:--:|
| Listings | 5,129 | 3,796 | 3,754 | 1,535 |
| Price per night | €123 | €100 | €89 | €240 |
| Guests · bedrooms | 3 · 1 | 4 · 1 | 4 · 1 | 6 · 3 |
| Listings the host runs | 15 | 5 | 1 | 11 |
| Reviews | 3 | 125 | 18 | 31 |
| Nights booked last year | 6 | 198 | 24 | 48 |
| Superhosts | 40% | 72% | 38% | 63% |

Three of the four kinds are about how a listing is **run**, not what it is: that follows from the columns chosen. The map shows where each kind is:

![The four kinds of Airbnb listing in Athens, each drawn in colour on the map of the city with the others in grey](../assets/images/04-representation-systems/w11-segments-light.svg#only-light)
![The four kinds of Airbnb listing in Athens, each drawn in colour on the map of the city with the others in grey](../assets/images/04-representation-systems/w11-segments-dark.svg#only-dark)

Every kind appears all over the city, so a kind of listing is not a neighbourhood. A policy aimed at professional operators would reach every district, not one.

## 4. Three kinds of unusual { .section-label }

"Unusual" is not one thing. A row can stand out because it is:

<div class="outcomes">
  <div class="outcome"><b>Real but rare.</b> A villa for 16 guests with ten bedrooms is unusual and perfectly correct. Removing it would make the data less true. It may deserve a group, or a model, of its own.</div>
  <div class="outcome"><b>A data problem.</b> 50 bedrooms in a single room, over €10,000 a night for a two-person room with 67 ordinary reviews. These are typing mistakes, placeholder values, or a field used for something else. Fix them if you can, flag them if you cannot.</div>
  <div class="outcome"><b>A different business.</b> A student room at €19 a night with a 100-night minimum is a long-term rental using a holiday platform. It is not an error, and it is not a holiday listing either: it answers a different question.</div>
</div>

No method can tell these apart from the numbers alone. What a method can do is **rank** rows by how unusual they look, so that a person checks the top of the list instead of 14,000 rows.

Four common ways of producing that ranking:

| Method | A row is unusual when | Good at |
|---|---|---|
| A rule | it breaks a condition you write ("over €3,000 for at most four guests") | values that are impossible on their own |
| Distance to its cluster centre | it sits far from the centre of its group | rows that fit no group well |
| PCA rebuild error (Week 10) | a few components rebuild it badly | rows that break the usual patterns between columns |
| Isolation forest | random cuts isolate it quickly | rows odd in any combination of columns, with little tuning |

## 5. The isolation forest { .section-label }

An isolation forest builds many random trees. Each tree picks a random column and a random value between that column's smallest and largest, splits the rows there, and keeps splitting each part the same way until every row is alone.

![An unusual point isolated after a few random cuts, and a typical point that needs many](../assets/images/04-representation-systems/w11-isolation-light.svg#only-light)
![An unusual point isolated after a few random cuts, and a typical point that needs many](../assets/images/04-representation-systems/w11-isolation-dark.svg#only-dark)

A row that is unlike the others sits in an empty part of the space, so a random cut separates it early. A typical row sits among many neighbours and needs many cuts. Averaged over hundreds of trees, **the number of cuts needed is a measure of how unusual a row is**: few cuts, very unusual.

In scikit-learn, `score_samples` returns that measure (lower means more unusual) and `predict` returns −1 for the rows it calls unusual. How many it calls unusual is set by **`contamination`**: the share of rows you expect to be unusual. That is your decision, not something the forest finds. Setting it to 1% means "show me the strangest 1%", whatever is there.

The forest needs no labels, no distance scale and no idea of what an unusual row looks like. It works on columns of different kinds, and it is fast. Its weakness follows from how it works: it looks at combinations of columns, so a row that is perfectly normal in nine columns and absurd in the tenth can be isolated late and slip through.

## 6. Look, then decide { .section-label }

**In the lab:** the forest flags 143 listings, the strangest 1%. Their median price is 4.6 times the typical one. The top of the list is villas, mansions and whole buildings for 16 guests at €700 to €2,200 a night; further down come very cheap single rooms, long-term rentals and the hotel room with 50 bedrooms.

![Athens listings, price against guests: the listings flagged by the isolation forest, and the listings broken by a simple price rule, which the forest missed](../assets/images/04-representation-systems/w11-unusual-light.svg#only-light)
![Athens listings, price against guests: the listings flagged by the isolation forest, and the listings broken by a simple price rule, which the forest missed](../assets/images/04-representation-systems/w11-unusual-dark.svg#only-dark)

Two checks change the picture:

- **A simple rule** (over €3,000 a night for at most four guests) finds 11 listings with prices from €3,000 to over €45,000 and ordinary reviews, almost certainly errors. The forest flagged **none** of them: in every other column they are ordinary.
- **A second method** (PCA rebuild error) agrees with the forest on only 27 of its 143 listings. "Unusual" depends on how it is measured.

So a sensible way of checking a table combines three things, in this order:

| Step | Does | Catches |
|---|---|---|
| 1 · Rules | flags values that are impossible on their own | prices, sizes and stays that cannot be true |
| 2 · A model | ranks everything else by how unusual it looks | odd combinations nobody thought to write a rule for |
| 3 · A person | looks at the top of both lists and decides what each row is | the difference between an error, a rare case and another business |

What should **never** happen is the model deleting rows on its own. Most of what it flags here is real, and deleting the villas would make the data less true, not cleaner.

## In the lab

| Section | What to look for |
|---|---|
| 1 · A first look | the most extreme value in each column, and which ones cannot be true |
| 3 · How many kinds? | the silhouette at every `k`, and the `k` at which one listing gets a cluster of its own |
| 4 · Name the kinds | a name for each segment, and where each one sits on the map |
| 5 · What does not fit? | where the flagged listings sit on the price and size plot |
| 6 · One by one | your sorting of ten listings into real, error, or another business |
| 7 · What the model misses | the rule's listings, and how many the forest caught |

## Check yourself

??? question "1 · You cluster customers, and from five groups on one cluster holds a single customer. What does that tell you, and what do you do?"
    That customer is far from everyone else, so far that a centre of its own lowers the inertia more than splitting any real group. Look at it first: it may be an error, or a real but extreme case. Then either deal with it (correct it, or set it aside and say so) or keep `k` low enough that it cannot capture a cluster. Do not report a segment of one.

??? question "2 · You set `contamination=0.05` and the forest flags 5% of your rows. Has it found that 5% of the data is wrong?"
    No. `contamination` is the share **you** asked to see: the forest flags the strangest 5% whatever is there. If the data had no problems at all it would still flag 5%. The share of rows that are really wrong can only be found by looking at what was flagged.

??? question "3 · A transaction is normal in every column except its amount, which is a thousand times the usual. The forest does not flag it. Why, and what would catch it?"
    The forest isolates rows that are odd across columns; one extreme column among many ordinary ones may not shorten the path by much. A rule on that column (an amount above some limit, or far above the customer's own usual amount) catches it directly. Rules and models catch different things.

??? question "4 · A colleague proposes deleting every listing the forest flags before building a price model. What do you say?"
    That most flagged listings are real: large villas, whole buildings, cheap long-term rooms. Deleting them would make the model worse at exactly those cases and hide them from the results. Correct or remove only what is shown to be an error, keep or model separately what is real but rare, and say in the model card what was done.

??? question "5 · Why leave location out of the columns used to find kinds of listing?"
    To find kinds by how listings are run and what they are, and then ask where each kind is. With location in, the clusters would partly become neighbourhoods, and the map would only show back what went in. Leaving a column out of the clustering and using it afterwards is a way of asking a question of the clusters.

## Summary

- On real data, choosing the columns is choosing what "alike" means. Start from the purpose, and say what the choice leaves out.
- A low silhouette is an honest answer: many tables are one cloud, and segments are borders drawn through it.
- Extreme rows can capture whole clusters. Find them, and decide what they are, before trusting a segmentation.
- Unusual rows are of three kinds: real but rare, data problems, and different businesses. They need different responses.
- An isolation forest ranks rows by how few random cuts isolate them. `contamination` is the share you choose to see.
- Rules catch impossible values, models catch odd combinations, and a person decides what each row is. Never let a model delete rows on its own.

**Next:** [Week 12 · From notebook to service](week-12-ml-systems.md): a model saved, served behind a small app, and watched once it is in use.

## Resources

- [scikit-learn: novelty and outlier detection](https://scikit-learn.org/stable/modules/outlier_detection.html), with isolation forest and the other methods side by side
- [Isolation forest](https://scikit-learn.org/stable/modules/outlier_detection.html#isolation-forest) in the scikit-learn guide
- [Week 09 · Clustering](week-09-clustering.md) and [Week 10 · Dimensionality reduction](week-10-dimensionality-reduction.md): the tools this week reuses
- Data: [Inside Airbnb](https://insideairbnb.com/get-the-data/), Athens, snapshot of 22 September 2026, CC BY 4.0
