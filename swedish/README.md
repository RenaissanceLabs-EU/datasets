# Swedish datasets on the Hugging Face Hub

A catalogue of every public dataset on the Hub that is Swedish, and a shortlist of the
ones useful for post-training a language model (SFT, DPO, RL).

Snapshot: Hub crawled 26 November 2026. Built from metadata only. Nobody has read the
rows of these datasets for this list, so nothing here says a dataset is good. Read a
sample before training on any of them.

## Files

| File | Contents |
|---|---|
| `catalogue.csv` | 1,577 datasets, one per line: rows, size, license, shape, tasks, downloads, dates, description |
| `catalogue.jsonl` | The same, plus column names and language lists |
| `build_catalogue.py` | Rebuilds both files from a local index |

## What counts as Swedish

A dataset is included when it carries the Hub tag `language:sv` (1,347 datasets) or when
its id contains `swedish`, `svensk`, `sweden`, `sverige`, or `sv` as a separate part
(230 more; the `match` column says which). 511 are **Swedish-focused**, meaning they
list three languages or fewer. The other 1,066 are multilingual sets that include Swedish.

Name matching was needed because many Swedish datasets have no language tag, including
several of the largest instruction sets below. It also lets in a few false matches.

## Shortlist for post-training

Rows are from the dataset viewer or the card. Tokens are a rough estimate: uncompressed
bytes divided by four. That counts every column, so datasets with a lot of metadata are
overstated; treat the figure as an upper bound within a factor of two.

### SFT: chat and instruction

| Dataset | Rows | ~Tokens | License | Notes |
|---|---|---|---|---|
| [openeurollm/Dolci-Instruct-SFT-translated-decontaminated](https://huggingface.co/datasets/openeurollm/Dolci-Instruct-SFT-translated-decontaminated) | 494,713 (sv) | | Apache-2.0 | Machine-translated, benchmark-decontaminated; 12 languages, 5.9M rows in all |
| [liu-nlp/smol-smoltalk-swedish](https://huggingface.co/datasets/liu-nlp/smol-smoltalk-swedish) | 456,780 | 910M | none declared | SmolTalk conversations in Swedish, `messages` format |
| [Lauler/flan-swedish](https://huggingface.co/datasets/Lauler/flan-swedish) | 3,529,600 | ~0.8B | none declared | FLAN tasks machine-translated to Swedish; each row also holds the English original and a back-translation, so about a third of the 2.5B total is Swedish |
| [nicher92/magpie_llama70b_200k_filtered_swedish](https://huggingface.co/datasets/nicher92/magpie_llama70b_200k_filtered_swedish) | 210,045 | | llama3.3 | Generated in Swedish, filtered from 550k, with quality and difficulty scores |
| [openeurollm/EuroMultiSynth-Instruct](https://huggingface.co/datasets/openeurollm/EuroMultiSynth-Instruct) | 104,862 (sv) | | Apache-2.0 | Written natively per language, 35 languages |
| [elliottdury/svenska-wikipedia-qa-small](https://huggingface.co/datasets/elliottdury/svenska-wikipedia-qa-small) | 100,099 | 4M | CC-BY-SA-3.0 | Synthetic Q&A grounded in Swedish Wikipedia |
| [timpal0l/OpenHermes-2.5-sv](https://huggingface.co/datasets/timpal0l/OpenHermes-2.5-sv) | 84,765 | 19M | MIT | Machine-translated OpenHermes |
| [skvarre/open-instruct-v1-sv](https://huggingface.co/datasets/skvarre/open-instruct-v1-sv) | 68,781 | 6M | none declared | Translated instruction data |
| [folkopinion/general-qa-swedish](https://huggingface.co/datasets/folkopinion/general-qa-swedish) | 34,463 | 3M | none declared | Question and answer pairs, no card |
| [skvarre/SlimOrca-SV-33k](https://huggingface.co/datasets/skvarre/SlimOrca-SV-33k) | 32,972 | 13M | none declared | Translated SlimOrca |

### Human-written Swedish

| Dataset | Rows | ~Tokens | License | Notes |
|---|---|---|---|---|
| [Human-Convs/Bluesky-Swedish-Multi-Turn-Conversations](https://huggingface.co/datasets/Human-Convs/Bluesky-Swedish-Multi-Turn-Conversations) | 252,196 | 23M | none declared | Social media threads; personal data and tone |
| [jbe/flashback-samhalle-8k](https://huggingface.co/datasets/jbe/flashback-samhalle-8k) | 150,000 | 159M | none declared | Flashback forum threads; expect toxic content |

### Government, law and casework

| Dataset | Rows | ~Tokens | License | Notes |
|---|---|---|---|---|
| [Statskontoretdatalabb/myndighetscrawl](https://huggingface.co/datasets/Statskontoretdatalabb/myndighetscrawl) | 3,410,477 | 198M | CC0 | Crawl of agency websites; raw text |
| [precisit/one-pass-sv-forms-synthetic](https://huggingface.co/datasets/precisit/one-pass-sv-forms-synthetic) | 294,409 | 86M | MIT | Synthetic Swedish forms with context, options and label |
| [nexoneAB/swedish-legal-decisions-raw-v1](https://huggingface.co/datasets/nexoneAB/swedish-legal-decisions-raw-v1) | 55,096 | 297M | CC-BY-NC-4.0 | Legal decisions; non-commercial |
| [PierreMesure/oppna-statsliggaren](https://huggingface.co/datasets/PierreMesure/oppna-statsliggaren) | 16,342 | 358M | CC0 | Statsliggaren: appropriation directions for agencies |
| [birgermoell/myndighetsbeslut](https://huggingface.co/datasets/birgermoell/myndighetsbeslut) | 12,558 | 22M | CC-BY-4.0 | Agency casework tasks with verifiable decisions |
| [tomdickson/riksbanken-qa](https://huggingface.co/datasets/tomdickson/riksbanken-qa) | 5,169 | 2M | Apache-2.0 | Q&A from Riksbanken monetary policy reports |
| [folkopinion/government-interpellation-qa-swedish](https://huggingface.co/datasets/folkopinion/government-interpellation-qa-swedish) | 3,822 | 3M | none declared | Riksdag interpellations as Q&A |
| [tomdickson/upphandlingsmyndigheten-qa](https://huggingface.co/datasets/tomdickson/upphandlingsmyndigheten-qa) | 2,329 | 2M | CC-BY-4.0 | Q&A on public procurement |
| [swelaw/swelaw](https://huggingface.co/datasets/swelaw/swelaw) | under 1M | | CC0 | Swedish law texts |

### DPO and preference

| Dataset | Rows | ~Tokens | License | Notes |
|---|---|---|---|---|
| [nicher92/magpie_llama70b_60k_filtered_swedish_DPO](https://huggingface.co/datasets/nicher92/magpie_llama70b_60k_filtered_swedish_DPO) | 61,568 | | none declared | Five answers per prompt ranked by a reward model; best and worst kept |
| [Emulated-Inc/tool-decision-training-pool](https://huggingface.co/datasets/Emulated-Inc/tool-decision-training-pool) | 23,919 | 9M | CC-BY-4.0 | Chosen and rejected tool-call decisions; 51 languages, Swedish share unknown |
| [jonasaise/dpo-swedish-interpreted](https://huggingface.co/datasets/jonasaise/dpo-swedish-interpreted) | 14,986 | 13M | MIT | Swedish preference pairs |
| [FredrikBL/Legal-Snigel-DPO](https://huggingface.co/datasets/FredrikBL/Legal-Snigel-DPO) | 1,998 | 1M | none declared | Swedish legal preference pairs |

### Keep out of training

These are evaluation sets, or contain them. Training on them contaminates the benchmark.

- Exams: `Ekgren/swedish_skolprov`, `serhany/swedish-medical-exams-mcq-1002`, `sarafuyu/swedish-medical-exams-mcq-1006`
- Translated benchmarks: `evajagodic/mmlu-sv-500`, `evajagodic/arc-sv-500`, `alexandrainst/m_mmlu`, `alexandrainst/m_arc`, `alexandrainst/scandi-qa`
- `jonasaise/swesat-skolprov-superlim-merged` (451,672 rows) includes SuperLim by name

## The catalogue in numbers

| | Datasets |
|---|---|
| All Swedish | 1,577 |
| Swedish-focused (three languages or fewer) | 511 |
| With a known row count | 1,030 |
| With a guessed shape (chat, instruction, qa, …) | 651 |
| Permissive license | 689 |
| Share-alike license | 178 |
| Non-commercial or no-derivatives | 92 |
| Other or custom license | 211 |
| No license declared | 407 |

## Reading the columns

- `shapes` is guessed from column names. It is empty when the columns are unknown.
- `license_class` buckets the tag the uploader chose. It is a filter, not a legal check.
- `rows_source` is `viewer` (measured by the Hub) or `card` (declared by the uploader).
- `approx_tokens` is bytes divided by four, for text-only datasets. Multilingual
  datasets count all their languages, so it overstates the Swedish part.
- `downloads` is the Hub's recent-download count. It measures attention.

## Rebuilding

```bash
python3 swedish/build_catalogue.py /path/to/hfmeta.db
```
