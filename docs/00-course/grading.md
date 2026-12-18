# Grading

One hundred points. Sixty from three team projects, forty from an individual exam.

<div class="points-bar">
  <div class="points-seg seg-team" style="flex: 20">
    <b>20</b>
    <span>Project 1</span>
  </div>
  <div class="points-seg seg-team" style="flex: 20">
    <b>20</b>
    <span>Project 2</span>
  </div>
  <div class="points-seg seg-team" style="flex: 20">
    <b>20</b>
    <span>Capstone</span>
  </div>
  <div class="points-seg seg-exam" style="flex: 40">
    <b>40</b>
    <span>Final exam</span>
  </div>
</div>

<div class="points-legend">
  <span class="legend-item legend-team">60 points · built in teams</span>
  <span class="legend-item legend-exam">40 points · on your own</span>
</div>

The split is the point. Sixty points reward what you can build with other people, which is how the work actually happens once you leave. Forty reward what you understand alone, which no team can carry for you.

## The projects { .section-label }

Each block ends with one. Each is worth twenty points, graded against a rubric published before the project opens.

<div class="outcomes">
  <div class="outcome"><b>Project 1 · Validated baseline.</b> A messy dataset, simple models only, and a pipeline you can defend.</div>
  <div class="outcome"><b>Project 2 · Model comparison.</b> Several model families, an equal tuning budget, and a claim about which differences are real.</div>
  <div class="outcome"><b>Project 3 · Capstone.</b> Your own problem, end to end, presented live.</div>
</div>

Full specifications are on the [projects pages](../05-projects/index.md).

## How a project is graded { .section-label }

| Criterion | Points | What earns them |
|---|:--:|---|
| **Method** | 8 | Correct splitting, no leakage, evaluation that fits the problem |
| **Execution** | 5 | The code runs, the pipeline is reproducible, results are what you claim |
| **Communication** | 4 | A README and report a stranger can follow, limitations named |
| **Craft** | 3 | Repo conventions, commit history, code someone else can read |

!!! tip "Where points are actually lost"
    Almost never on modelling. They go on a leaked feature, a repo that will not clone and run, a conclusion the measured variance does not support, and a README written at midnight. Three of those four are settled before you write a line of model code.

Each criterion is split into bands on the [rubrics page](../05-projects/rubrics.md), so you can see what separates seven points from five before you start. How a team grade becomes your grade, and how work is handed in, are on the [rubrics](../05-projects/rubrics.md) and [submission](../05-projects/submission-guide.md) pages.

## The final exam { .section-label }

Forty points, individual, closed book except for one page of notes you write yourself. Five cases, eight points each. Every case gives you a situation, such as a confusion matrix, a table of scores or a few lines of code, and asks three things about it.

| Step | Points per case | What it asks |
|---|:--:|---|
| **a · Recall** | 2 | Say what the idea in the situation is, in plain words. |
| **b · Analyse** | 3 | Calculate or read something from what you are given, and say what it shows. |
| **c · Transfer** | 3 | Decide what to do, usually after something in the situation changes. |

Across the paper that is 10 points for recall, 15 for analysis and 15 for transfer. You never need to remember a formula: the ones you need are printed on the paper. The [exam page](../07-exam/index.md) has an example and the practice cases for each block.

!!! success "How to prepare"
    Reread your own project logs. Most exam questions resemble something that went wrong in one of your three projects.

## A little extra { .section-label }

Work that clearly goes beyond a brief can earn a small bonus: an extension done properly, something built that helps the whole class, a real error found in these materials, or help given to other teams that they credit. Bonuses are modest and at my discretion, they are never needed for full marks, and the total is still capped at 100.

## Grades { .section-label }

| Points | Grade |
|---|:--:|
| 95 to 100 | **10** |
| 85 to 94 | **9** |
| 75 to 84 | **8** |
| 65 to 74 | **7** |
| 55 to 64 | **6** |
| 45 to 54 | **5** |
| Below 45 | **4** (fail) |

!!! info "Passing needs both halves"
    You need 45 points overall **and** at least 15 of the 40 exam points. A team cannot carry you to a pass. This is the one place where the individual component is a gate rather than a weight.

---

Team formation, peer review, and deadlines are set out in each project brief when the project opens. See also the [rubrics](../05-projects/rubrics.md) and [how to submit](../05-projects/submission-guide.md).

**Next:** [Week 1](../02-data-pipeline/week-01-problem-framing.md)
