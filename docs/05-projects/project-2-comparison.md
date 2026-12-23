# Project 2 · A defensible model comparison

<p class="block-sub">Two questions, four teams, one fair contest.</p>

!!! abstract "At a glance"
    - **Teams:** three people, two teams on each question, working separately
    - **When:** Weeks 5 to 8, presented in the Week 8 Defend hour
    - **Worth:** 20 points
    - **Data:** Airbnb listings (Athens, or a city you choose) · a bank's phone campaigns
    - **Models:** linear or logistic regression, a decision tree, a random forest, `HistGradientBoosting` and XGBoost

Project 1 asked whether there is a pattern, honestly measured. Project 2 takes that for granted and asks three harder questions about models:

<div class="outcomes">
  <div class="outcome"><b>Which model is better?</b> On the same data, with the same features, after the same amount of tuning.</div>
  <div class="outcome"><b>Is the difference real?</b> Or would it disappear on another month, another sample, another set of listings?</div>
  <div class="outcome"><b>Is it the model, or the features?</b> How much of the gap a simple model can close when you give it better features.</div>
</div>

Doing the data work properly is still part of the project, and still graded. But most of your time goes into the comparison, and the comparison is what you defend.

---

## Who works on what { .section-label }

Every team switches type: if your Project 1 question predicted a number, you now predict a label, and the other way round.

| Teams | Project 1 | Project 2 | Type |
|:--:|---|---|---|
| **A, B** | The fare, the duration | **Who to call** · a bank's phone campaign | Classification |
| **C, D** | The crawl, the tip | **Price a new listing** · Airbnb | Regression |

The two teams on a question work **separately**, with their own repositories, and present one after the other. Same question, two sets of decisions: the class gets to see where they differ and why.

---

## Your question { .section-label }

Choose your team's tab. Everything in it is the minimum expected.

=== "C, D · Price a new listing"

    ### What should a new listing charge per night?

    **Type:** regression · **Predicted at:** the moment a host creates the listing · **Target:** `price`, per night

    A host is putting a flat on Airbnb for the first time. They enter what the flat is, where it is and who they are, and the tool suggests a nightly price. Your model is that suggestion.

    #### The data

    [Inside Airbnb](https://insideairbnb.com/get-the-data/) publishes what Airbnb shows publicly about every listing in a city, every quarter. We start from **Athens, snapshot of 22 September 2026**. You may switch to another city on that page; if you do, use its most recent snapshot, say so in `PROBLEM.md`, and keep the same city for the whole project.

    | File | What it holds |
    |---|---|
    | `listings.csv.gz` | One row per listing: the flat, the host, the location, the price, the reviews |
    | `neighbourhoods.geojson` | Neighbourhood boundaries, for maps |

    The data is free to use under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), on one condition: **credit Inside Airbnb**, with the city and the snapshot date, in your README. Inside Airbnb asks that its data is not republished, so do not commit it: your script downloads it from their site.

    ??? example "The download script, `data/get_data.py`"
        ```python
        """Download the Project 2 Airbnb data into data/raw/. Run from the repository root:
            python data/get_data.py
        To use another city, copy its path from https://insideairbnb.com/get-the-data/
        (the part between data.insideairbnb.com/ and /data/) into CITY.
        """
        import urllib.request
        from pathlib import Path

        CITY = "greece/attica/athens/2026-09-22"
        BASE = f"https://data.insideairbnb.com/{CITY}/"
        FILES = {
            "data/listings.csv.gz": "listings.csv.gz",
            "visualisations/neighbourhoods.geojson": "neighbourhoods.geojson",
        }

        raw = Path(__file__).resolve().parent / "raw"
        raw.mkdir(parents=True, exist_ok=True)

        for remote, local in FILES.items():
            if not (raw / local).exists():
                print(f"downloading {remote}")
                request = urllib.request.Request(BASE + remote, headers={"User-Agent": "Mozilla/5.0"})
                with urllib.request.urlopen(request) as response:
                    (raw / local).write_bytes(response.read())

        print("ready:", sorted(p.name for p in raw.iterdir()))
        ```

    **Load it:**

    ```python
    import pandas as pd

    listings = pd.read_csv("data/raw/listings.csv.gz", parse_dates=["host_since", "first_review", "last_review"])
    listings["price"] = listings["price"].str.replace(r"[^\d.]", "", regex=True).astype(float)
    ```

    !!! note "Five facts to know before you start"
        - **`price` is text**, like `"$85.00"`, and is empty for listings that are not currently bookable. Check which currency your city uses.
        - **Every price is today's price**, even for a listing that is ten years old. Your model answers "what does a listing like this charge now?"
        - **A new listing has no reviews.** Review scores, review counts, `first_review`, `last_review` and `reviews_per_month` describe the listing's past, which a new listing does not have.
        - **Some columns are computed from the price**, such as `estimated_revenue_l365d`. Others, like `availability_*` and `estimated_occupancy_l365d`, describe how the listing has been booked since it was created.
        - **`amenities` is one long text field** holding a list. Pulling useful features out of it is part of the data work.

    #### The split, the same for both teams

    The test set should look like the listings your tool will see: new ones. Use `first_review` as the date a listing became active, and count back from the snapshot date.

    | Part | Listings first reviewed | Used for |
    |---|---|---|
    | **Train** | more than 24 months before the snapshot | fitting |
    | **Validation windows** | 24–18, 18–12 and 12–6 months before | every choice, scored on each window separately |
    | **Test** | in the last 6 months | one final look |

    Listings with **no review at all** cannot be dated: they may be brand new or long inactive. Describe them in your audit, and leave them out of every part. If your test set has fewer than 1,000 listings, extend it to 9 months and say so.

    #### The data work expected

    - Turn `price` into a number. Decide what to do with empty prices and with extreme ones, such as €5 or €5,000 a night, and write down how many listings each decision removes.
    - Sort every column into three groups: **known when the listing is created**, **learned from other listings** (fit on training rows only), and **forbidden**. This table is the most important page of your project.
    - Pull at least three features out of `amenities`, and decide what to do with `bathrooms_text`, `property_type` and the host columns.
    - Map the median price by neighbourhood. Then decide whether to predict the price or its logarithm, and show why.

    #### The decision

    The tool shows a suggested price with a range around it. How wide must the range be for **80% of new listings** to fall inside it? Report it in euros (or your city's currency) and as a percentage of the price.

    **Report:** MAE in currency, and the share of test listings whose prediction is within 20% of the real price.

    **Watch out for:** location. Price depends on where a flat is in a way a straight line through latitude and longitude cannot follow. That is exactly where your models will differ, so look at it on a map.

    !!! success "A strong project"
        Shows on a map where the linear model fails, measures how much of that gap better features close, and gives a host a price range that is honest about how wrong it can be.

=== "A, B · Who to call"

    ### Which customers should the bank call?

    **Type:** classification · **Predicted at:** before the call · **Target:** `y`, whether the customer subscribes to a term deposit

    A Portuguese bank sells term deposits by phone. The call centre can only make so many calls in a month. Your model decides who is on the list.

    #### The data

    The [Bank Marketing dataset](https://archive.ics.uci.edu/dataset/222/bank+marketing) from the UCI repository: **41,188 calls from May 2008 to November 2010**, one row each, with the customer, the call, the history of earlier campaigns, and five economic indicators. About 11% of calls end in a subscription. It is free to use under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Cite it in your README as: S. Moro, P. Cortez and P. Rita (2014), *A data-driven approach to predict the success of bank telemarketing*, Decision Support Systems.

    | File | What it holds |
    |---|---|
    | `bank-additional-full.csv` | All 41,188 calls, in time order, separated by `;` |
    | `bank-additional-names.txt` | The meaning of every column, from the authors |

    ??? example "The download script, `data/get_data.py`"
        ```python
        """Download the Project 2 bank data into data/raw/. Run from the repository root:
            python data/get_data.py
        """
        import io
        import urllib.request
        import zipfile
        from pathlib import Path

        URL = "https://archive.ics.uci.edu/static/public/222/bank+marketing.zip"
        WANTED = ("bank-additional-full.csv", "bank-additional-names.txt")

        raw = Path(__file__).resolve().parent / "raw"
        raw.mkdir(parents=True, exist_ok=True)

        if not all((raw / name).exists() for name in WANTED):
            print("downloading the UCI archive")
            outer = zipfile.ZipFile(io.BytesIO(urllib.request.urlopen(URL).read()))
            inner_name = next(n for n in outer.namelist() if n.endswith("bank-additional.zip"))
            inner = zipfile.ZipFile(io.BytesIO(outer.read(inner_name)))
            for member in inner.namelist():
                if member.endswith(WANTED):
                    (raw / Path(member).name).write_bytes(inner.read(member))

        print("ready:", sorted(p.name for p in raw.iterdir()))
        ```

    **Load it:**

    ```python
    import pandas as pd

    calls = pd.read_csv("data/raw/bank-additional-full.csv", sep=";")
    calls["target"] = (calls["y"] == "yes").astype(int)
    ```

    !!! note "Five facts to know before you start"
        - **`duration` is the length of the call**, known only after it ends. A call that lasts zero seconds always ends in "no". The authors say it should be left out of any realistic model.
        - **`pdays = 999` means "never contacted before"**, not 999 days.
        - **Many categories are literally `"unknown"`**: in job, marital status, education, default, housing and loan.
        - **There is no year column.** The rows are in time order, and `month` repeats every year. The row number is your clock.
        - **The economic indicators** (`emp.var.rate`, `cons.price.idx`, `cons.conf.idx`, `euribor3m`, `nr.employed`) are national figures, the same for every call in a period. They change sharply during the 2008 financial crisis.

    #### The split, the same for both teams

    The data runs in time order, so the split does too, by row number.

    | Part | Rows | Used for |
    |---|---|---|
    | **Train** | 1 to 24,000 | fitting |
    | **Validation windows** | 24,001–28,000 · 28,001–32,000 · 32,001–36,000 | every choice, scored on each window separately |
    | **Test** | 36,001 to 41,188 | one final look |

    #### The data work expected

    - Show why `duration` must go, with numbers, and check every other column against the moment before the call.
    - Decide what `"unknown"` means in each column (a category, or a missing value?) and what to do with `pdays = 999`. Write each decision down.
    - Show the share of calls that end in "yes" in every part of the split. It is not stable: explain what that does to PR AUC, and why lift is easier to compare.
    - Decide whether the economic indicators belong in the model. They carry real information, but they also tell the model *when* a call happened. Argue your choice.

    #### The decision

    The call centre can call **10% of the customers** in the test period. Who is on the list, how many subscriptions does that list bring in, and how many would 10% chosen at random bring in?

    **Report:** PR AUC with its no-skill reference, and lift in the top 10%.

    **Watch out for:** a small gap. On this data, logistic regression may come close to boosting. If it does, a defensible comparison says so plainly and asks whether the extra model is worth what it costs.

    !!! success "A strong project"
        Removes `duration` with evidence, compares models with lift as well as PR AUC, and ends with a clear answer to "is boosting worth it here?", backed by an interval.

---

## The comparison { .section-label }

The same for both questions. This is what you defend.

| Step | What you do | Where it was taught |
|:--:|---|---|
| **1 · The floor** | Predict the training median, or call at random. Every model is judged against this. | [Week 04](../02-data-pipeline/week-04-evaluation.md) |
| **2 · The ladder** | Linear or logistic regression, a decision tree, a random forest, `HistGradientBoosting`, XGBoost, all on **the same table and the same features**. | [Weeks 05–07](../03-models-optimization/index.md) |
| **3 · A fair contest** | **Eight settings per model family**, chosen before you start. For boosting, the number of rounds comes from validation, not a random slice of training. | [Week 07](../03-models-optimization/week-07-boost.md) |
| **4 · Model or features?** | Give the linear model better features: interactions, transformed columns, groupings. Measure how much of its gap to the best model closes. | [Week 06](../03-models-optimization/week-06-trees-forests.md) |
| **5 · Several windows** | Score every model on the three validation windows. Report the mean **and** the spread. | [Week 08](../03-models-optimization/week-08-choose.md) |
| **6 · Choose, then test once** | Pick one model, with a reason. Score it on the test set once, with a paired bootstrap interval for its difference from the runner-up. | [Week 08](../03-models-optimization/week-08-choose.md) |

Your scoreboard has one row per model and these columns:

| Model | Settings tried | Windows 1 · 2 · 3 | Mean (spread) | Fit time | Explain one prediction? |
|---|:--:|:--:|:--:|:--:|:--:|
| Floor | – | | | – | yes |
| Linear or logistic | 8 | | | | yes |
| … | 8 | | | | |

The spread is the worst window minus the best. A model that wins on the mean but swings widely between windows needs a reason before you choose it.

!!! tip "The test set"
    The test set is opened once, for the one model you chose, after every other decision is made. A test score that changed a decision is no longer a test score.

---

## Week by week { .section-label }

| Week | Stage | In your repository by the end of the week |
|:--:|---|---|
| **05–06** | Data | `PROBLEM.md`, the audit, the column table (known, learned, forbidden), the split, the floor, and a first linear or logistic model |
| **07** | Contest | The tree, the forest and both boosting libraries on an equal budget, and the model-or-features experiment |
| **08** | Choose | The windows, the test set opened once, `COMPARISON.md`, `MODEL_CARD.md`, and the presentation |

---

## What to hand in { .section-label }

One GitHub repository per team, following the [repo conventions](../01-toolkit/repo-conventions.md).

| File | What it shows |
|---|---|
| `notebooks/01-data.ipynb` | The audit, the cleaning decisions, the column table and the split |
| `notebooks/02-baselines.ipynb` | The floor and the first linear or logistic model |
| `notebooks/03-contest.ipynb` | Every model on an equal budget, and the model-or-features experiment |
| `notebooks/04-choose.ipynb` | The windows, the choice, the one look at the test set, the decision |
| `data/get_data.py`, `src/` | The download, and the cleaning and pipeline code the notebooks import |
| `PROBLEM.md` | The question, the moment of prediction, the target, the metric, and the floor |
| `COMPARISON.md` | The short technical report: the scoreboard, what you claim, and the interval behind each claim |
| `MODEL_CARD.md` | The chosen model, how good it is, and where it fails |
| `README.md` | How to run everything from a fresh clone, the data credit, and any use of AI |

---

## Presentation and grading { .section-label }

**Presentation:** 20 minutes per team in the Week 8 Defend hour. The two teams on the same question go one after the other. Show your scoreboard, your answer to "is it the model or the features?", the model you chose and why, and where it fails. Any member may be asked about any part of the project.

**Grading:** the same four criteria as [Project 1](project-1-pipeline.md#how-it-is-graded): **Method** 8, **Execution** 5, **Communication** 4, **Craft** 3. Here, method means a fair contest, a moment of prediction every feature respects, a test set opened once, and claims backed by intervals. The grade is individual, as always: what you can explain about the work sets what you earn. The [rubrics page](rubrics.md) has the detail.

!!! tip "What earns the points"
    A fair comparison, not a high score. "Logistic regression is within 0.01 of boosting, and here is the interval" is a full-marks result if it is honestly measured.

??? question "Before you submit: the checklist"
    - [ ] A fresh clone runs from the README, from `python data/get_data.py` to the last notebook
    - [ ] No feature uses information from after the moment of prediction
    - [ ] Every model saw the same table, with the same features
    - [ ] Every model family had the same number of settings tried
    - [ ] Every model is scored on all three validation windows, with mean and spread
    - [ ] The test set was opened once, for one model, with a paired bootstrap interval
    - [ ] `COMPARISON.md` answers "is it the model or the features?" with numbers
    - [ ] `MODEL_CARD.md` says where the model fails
    - [ ] The README credits the data source and declares any use of AI

---

**See also:** [all projects](index.md) · [Block 2 overview](../03-models-optimization/index.md) · [how tree-based models work](../03-models-optimization/tree-models.md) · [rubrics](rubrics.md)
