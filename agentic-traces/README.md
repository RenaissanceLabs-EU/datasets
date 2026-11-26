# Agentic traces on the Hugging Face Hub

A catalogue of public Hub datasets that hold traces of language-model agents: full
runs with tool calls, observations and results, from coding, terminal, web and
tool-calling agents.

Snapshot: Hub crawled 26 November 2026. Built from metadata only (tags, names and
column names). Nobody has opened these datasets for this list, and the grouping is
keyword rules, so expect some entries in the wrong group.

## File

`catalogue.csv` has 18,765 datasets, sorted by tier and then downloads. Columns: `id`,
`url`, `tier`, `kind`, `rows`, `license`, `gated`, `downloads`, `likes`, `created`,
`last_modified`, `shapes`, `matched_on`, `columns`.

## Tiers

| Tier | Datasets | What it is |
|---|---|---|
| A agent traces | 11,514 | Tagged or named as traces, trajectories or rollouts, or tagged with an agent harness |
| B computer/web use | 1,631 | Tagged computer-use, web-agent or browser-agent, without a trace tag |
| C tool-calling data | 3,543 | Function-calling and tool-use data; mostly single calls, not full runs |
| E agent-tagged, other | 2,077 | Tagged agent or agentic, nothing more specific |

Robotics and reinforcement-learning episode data (8,651 datasets, mostly LeRobot) was
matched by the same keywords and left out.

## Kinds within tier A

| Kind | Datasets | Note |
|---|---|---|
| coding agents | 2,759 | SWE-agent, OpenHands, Claude Code, Codex and similar |
| terminal agents | 1,635 | Terminal-Bench and Harbor runs |
| evaluation runs | 918 | Per-run traces from benchmark evaluations |
| tool-calling agents | 499 | Multi-step tool use outside code and terminals |
| web and computer use | 137 | Browser, desktop and mobile agents |
| reasoning traces (no tools) | 109 | Reasoning or rollout data without tool use |
| benchmark or environment | 712 | Task sets and environments, without traces |
| other agent traces | 4,745 | Unsorted. Mixes real agent traces with unrelated "trajectory" data such as aircraft tracks and GPS logs |

The first five kinds, about 5,950 datasets, are the ones that are clearly agent traces.

## Things to know before using the list

- Two accounts, `DCAgent` and `DCAgent2`, publish 3,764 of the tier A datasets.
- About 8,200 tier A datasets declare no license.
- Popular datasets are re-uploaded under other accounts, so the count includes copies.
- `rows` is empty where neither the card nor the dataset viewer gives a count.
- `matched_on` shows which signal put a dataset on the list, for example `tag:harbor`,
  `col:trajectory`, `shape:tool_use` or `name`.

## How it was built

From the [hf-dataset-search](https://github.com/RenaissanceLabs-EU/skills) index:
datasets with a matching tag, a matching column name, a guessed shape of `trajectory`
or `tool_use`, or an id containing trace, trajectory or rollout. Tiers and kinds were
then assigned by keyword rules on ids and tags.
