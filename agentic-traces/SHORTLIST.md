# License-Verified, Loop-Audited Agentic Traces Shortlist

Audited on **2026-11-29** by sampling up to 100 live rows per dataset via the Hugging Face Dataset Viewer API from `catalogue.csv` (18,765 candidates from `hf-dataset-search`).

## Metrics (aligned with Marin `#12264`)

- **Consec loop (`>=3x`)**: trajectories with 3+ identical assistant turns/tool calls in a row, **ignoring interleaved `user`/`tool` observation turns** (catches Terminus-2 / terminal stalls).
- **Spread repeat (`>=30%`)**: trajectories with `>=4` assistant turns where `>=30%` of assistant actions are exact duplicates anywhere in the run.
- **Doom suffix**: any assistant message ending in 4+ consecutive repeats of a `>=20`-char chunk/line.
- **Malformed**: empty assistant turns with no tool call, or invalid JSON in tool-call arguments.
- **License**: re-verified live against the HF Hub API `cardData.license` / `license:` tags (permissive only).

## Multi-turn agentic traces (`11` audited datasets)

| Dataset | Kind | License | Rows | Avg turns | Consec loop | Spread repeat | Doom suffix | Malformed |
|---|---|---|---:|---:|---:|---:|---:|---:|
| [`jedisct1/security-audits`](https://huggingface.co/datasets/jedisct1/security-audits) | coding agents | `mit` | 35,219 | 4.0 | 0.0% | 0.0% | 0.0% | 0.0% |
| [`jupyter-agent/jupyter-agent-dataset`](https://huggingface.co/datasets/jupyter-agent/jupyter-agent-dataset) | tool-calling | `apache-2.0` | 5,489 | 5.7 | 0.0% | 0.0% | 0.0% | 0.0% |
| [`lockon/glaive_toolcall_en`](https://huggingface.co/datasets/lockon/glaive_toolcall_en) | tool-calling | `apache-2.0` | 1,000 | 2.7 | 0.0% | 0.0% | 0.0% | 0.0% |
| [`choucsan/mimo-claude-code-traces-1k`](https://huggingface.co/datasets/choucsan/mimo-claude-code-traces-1k) | coding agents | `mit` | 1,017 | 5.2 | 0.0% | 0.0% | 0.0% | 0.0% |
| [`FineEnvs/SmolDataEnvs-sft`](https://huggingface.co/datasets/FineEnvs/SmolDataEnvs-sft) | tool-calling | `mit` | 4,677 | 5.3 | 0.0% | 0.0% | 0.0% | 0.0% |
| [`openbmb/UltraData-SFT-Agent-2609`](https://huggingface.co/datasets/openbmb/UltraData-SFT-Agent-2609) | tool-calling | `apache-2.0` | 22,770 | 51.8 | 0.0% | 0.0% | 0.0% | 0.0% |
| [`Lego-X/LegoFlow-SWE`](https://huggingface.co/datasets/Lego-X/LegoFlow-SWE) | coding agents | `apache-2.0` | 5,014 | 99.3 | 0.0% | 0.0% | 0.0% | 0.0% |
| [`open-thoughts/AgentTrove`](https://huggingface.co/datasets/open-thoughts/AgentTrove) | terminal agents | `apache-2.0` | 1,696,847 | 4.9 | 0.0% | 0.0% | 0.0% | 0.0% |
| [`Agent-Ark/Toucan-1.5M`](https://huggingface.co/datasets/Agent-Ark/Toucan-1.5M) | tool-calling | `apache-2.0` | 518,516 | 9.5 | 0.0% | 0.0% | 0.0% | 1.0% |
| [`armand0e/claude-fable-5-claude-code`](https://huggingface.co/datasets/armand0e/claude-fable-5-claude-code) | coding agents | `mit` | 63 | 69.7 | 1.6% | 0.0% | 0.0% | 0.0% |
| [`SWE-bench/SWE-smith-trajectories`](https://huggingface.co/datasets/SWE-bench/SWE-smith-trajectories) | coding agents | `mit` | 24,100 | 26.2 | 0.0% | 7.0% | 0.0% | 0.0% |

## Single-turn / short tool-calling datasets (`2` audited)

| Dataset | License | Rows | Avg turns | Doom suffix | Malformed |
|---|---|---:|---:|---:|---:|
| [`NousResearch/hermes-function-calling-v1`](https://huggingface.co/datasets/NousResearch/hermes-function-calling-v1) | `apache-2.0` | 1,893 | 1.0 | 0.0% | 0.0% |
| [`nvidia/Nemotron-SFT-Math-v4`](https://huggingface.co/datasets/nvidia/Nemotron-SFT-Math-v4) | `cc-by-4.0,cc-by-sa-4.0` | 545,431 | 1.0 | 0.0% | 0.0% |

## Limits

- Sample size is up to 100 rows from the start of the default split (fast viewer audit, not a full-corpus scan).
- Detects exact duplicate actions and verbatim suffix loops; does not catch semantic loops where arguments vary slightly (e.g. incrementing flags or retrying different spellings).
- License check verifies the Hub card's declared permissive tag, not upstream provenance of every trace inside the dataset.
