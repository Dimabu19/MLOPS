# Session 7 — Teaching plan

Updated 1 December 2026. English exercises/slides; Hebrew instructor notes. All records and service facts are synthetic.

Part 1 is 18 minutes. The five parts total 173 minutes; reserve 7 flexible minutes for technical support within the 180-minute session. Hands-on work remains 95 minutes. Setup and breaks are separate.

| Slide | Stable ID | Title | Minutes | Hands-on |
| ---: | --- | --- | ---: | ---: |
| 1 | p1-objectives | What should we monitor? | 1 | 0 |
| 2 | p1-01 | Is the API Healthy? | 1 | 0 |
| 3 | p1-02 | One Request, Two Checks | 1 | 0 |
| 4 | p1-03 | Service Health vs Prediction Quality | 1 | 0 |
| 5 | p1-04 | Signals Beyond HTTP | 1 | 0 |
| 6 | p1-05 | Monitor Without Private Messages | 1 | 0 |
| 7 | p1-06 | Lab 1: Monitor Without Reading | 11 | 10 |
| 8 | p1-07 | What Did Health Checks Miss? | 1 | 0 |
| 9 | p2-objectives | Drift in SMS messages | 1 | 0 |
| 10 | p2-01 | Today's SMS Looks Different | 1 | 0 |
| 11 | p2-02 | Data Drift | 2 | 0 |
| 12 | p2-03 | Concept Drift | 2 | 0 |
| 13 | p2-04 | A Pattern, Different Labels | 3 | 0 |
| 14 | p2-05 | Two Different Changes | 2 | 0 |
| 15 | p2-06 | Drift Is a Warning | 2 | 0 |
| 16 | p2-07 | Message Length | 1 | 0 |
| 17 | p2-08 | URL-like Patterns | 1 | 0 |
| 18 | p2-09 | Lab 2: Calculate and Probe | 16 | 15 |
| 19 | p2-10 | What Changed? What Is Still Unknown? | 4 | 0 |
| 20 | p3-objectives | A simple monitoring report | 1 | 0 |
| 21 | p3-01 | From Checks to Monitoring Reports | 1 | 0 |
| 22 | p3-02 | Meet Evidently | 1 | 0 |
| 23 | p3-03 | Two Batches, Two Features | 1 | 0 |
| 24 | p3-04 | Read the Real Report | 1 | 0 |
| 25 | p3-05 | Explain One Chart | 2 | 0 |
| 26 | p3-06 | Changed Data, Unknown Accuracy | 1 | 0 |
| 27 | p3-07 | Lab 3: Calculate and Experiment | 25 | 25 |
| 28 | p3-08 | What Evidence Comes Next? | 2 | 0 |
| 29 | p4-objectives | What happens after an alert? | 1 | 0 |
| 30 | p4-01 | We Detected Drift. Now What? | 4 | 0 |
| 31 | p4-02 | Inspect Before Acting | 3 | 0 |
| 32 | p4-03 | Input Change or Processing Bug? | 4 | 0 |
| 33 | p4-04 | Where Did We Measure? | 3 | 0 |
| 34 | p4-05 | Do We Have Quality Evidence? | 3 | 0 |
| 35 | p4-06 | Three Possible Actions | 4 | 0 |
| 36 | p4-07 | A Candidate Must Earn Its Release | 3 | 0 |
| 37 | p4-08 | Choose the Next Action | 5 | 0 |
| 38 | p5-objectives | Guided lab and recap | 1 | 0 |
| 39 | p5-01 | Your Monitoring Incident | 1 | 0 |
| 40 | p5-02 | Mission and Personal Checks | 3 | 0 |
| 41 | p5-03 | Read the Incident, Complete Checks | 15 | 15 |
| 42 | p5-04 | Generate the Report, Test the Alert | 20 | 20 |
| 43 | p5-05 | Choose and Justify an Action | 10 | 10 |
| 44 | p5-06 | Share Findings and Recap | 3 | 0 |
| 45 | p5-07 | Carry Evidence into Session 8 | 2 | 0 |

## Lab progression

1. Lab 1: 10 minutes, body-free log calculations then a separate label reveal (2/4/3/1).
2. Lab 2: 15 minutes, three summaries and four URL probes (2/5/3/5).
3. Lab 3: 25 minutes, calculate rates, generate a report and run a separate feature experiment (5/10/7/3).
4. Lab 4: 45 minutes, incident/code/report/thresholds/decision (5/10/10/10/10). Personal notes only.

Data drift alone does not establish concept drift or lower quality. An active model can be evaluated on a new labelled sample with matching predictions; unlabelled traffic alone cannot provide precision/recall. Check collection and processing before choosing an action. No training or deployment occurs in these labs.
