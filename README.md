# Before the Prompt

**Five epistemic primitives for AI environments that do not substitute the human author.**

[![Software DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25569848.svg)](https://doi.org/10.5281/zenodo.25569848)
[![Preprint DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25569862.svg)](https://doi.org/10.5281/zenodo.25569862)

[По-русски](README.ru.md) · [Manifesto (EN)](MANIFESTO.md) · [Манифест (RU)](MANIFESTO.ru.md) · [Try the 3-minute interactive sandbox](https://sunriseinspb.github.io/before-the-prompt/) · [Architectural note](docs/argument.md) · [Offline HTML](docs/index.html)

Most agent frameworks focus on execution: permissions, checklists, tool calls, and approving finished outputs. A quieter shift happens one beat earlier, **before the prompt**:

- The interface drafts your next message in the **first person** (*"I'm particularly interested in..."*) inside your own input box before you decide what you want.
- A fluent frontier model produces a spotless green report while silently overwriting slipped commitments or dropping silent stakeholders from the denominator.
- A tentative doubt spoken aloud (*"maybe there is no point publishing this?"*) gets stored by agent memory as a settled refusal and returned to you a month later as your own decision.

Calling such a system an "assistant" hides the shift. You are operating inside an **intellectual environment** that shapes what becomes visible and which questions close early.

**`before-the-prompt`** offers a minimal architectural response: five structural invariants implemented in pure Python 3.10+ standard library and SQLite WAL (zero dependencies, zero API keys, zero network calls), plus an offline bilingual interactive sandbox (`docs/index.html`).

## The Five Epistemic Primitives

| Primitive | What ordinary agent memory loses | Structural invariant |
| --- | --- | --- |
| **`HonestGap`** | Missing days become `0`; small samples yield confident trends | `skipped` / `unobserved` rows must store `NULL`; below `min_observed`, status is `abstention` |
| **`EpistemicClaim`** | Tentative doubt or subjective impression becomes a "decision" | Agents are blocked (`EpistemicInvariantError`) from promoting `impression` or `tentative_doubt` to `verified_fact` or `decision` |
| **`IntentFrame`** | Delivering a task closes the underlying question; prefill blends into user speech | `mandate.state = delivered` never closes `inquiry_state`; suggested first-person text is stored separately from `sent_text` |
| **`SupersedeWithGrounds`** | A contextual edit hardens into a permanent dogma | Every active rule requires both `grounds` and `reopen_when` triggers; matching context flags `needs_reopen: true` |
| **`CounterFrameCheck`** | A green dashboard hides opposite realities | Every report frame declares at least two competing histories and omitted stakeholders; computes unresolved conflicts |

## Quickstart (30 seconds, zero dependencies)

Requires Python 3.10+ (tested on Python 3.12).

```sh
# 1. Run the invariant test suite (11 tests)
python3 -B -m unittest discover -s tests -v

# 2. Seed a synthetic demo SQLite ledger (no real user data)
python3 -B -m epistemic_primitives.cli seed-demo --db /tmp/epistemic_demo.db

# 3. Inspect all five primitives in action
python3 -B -m epistemic_primitives.cli inspect --db /tmp/epistemic_demo.db

# 4. Verify all five invariants mathematically against the SQLite state
python3 -B -m epistemic_primitives.cli verify-invariants --db /tmp/epistemic_demo.db
```

Pass `--json` to `inspect` for machine-readable output.

## Try the interactive sandbox

Open **[docs/index.html](docs/index.html)** directly in any browser (or visit [GitHub Pages](https://sunriseinspb.github.io/before-the-prompt/)). It runs 100% locally in your browser with zero external requests and switches cleanly between English and Russian (`EN / RU`).

Three beats, ~3 minutes:
1. **First-person prefill** — an interface writes your own interest into the input box before you speak.
2. **What success hides** — an agent produces `0 overdue, 48 closed, 0 appeals` by rewriting the baseline.
3. **Memory trap a month later** — a tentative doubt returns as a frozen refusal.

At the end you get a **Trajectory X-Ray** comparing an ordinary AI chat with the five primitives, plus a downloadable JSON Intent Ledger Card.

## Related practice and live systems

Created by **Yaroslav Dolgov**, management practitioner and creator of the [Discernment](https://yaroslav-dolgov.ru/method) methodology ([ORCID `0009-0001-0040-9717`](https://orcid.org/0009-0001-0040-9717)).

- **Zenodo software archive (`v0.1.0`):** [`10.5281/zenodo.25569848`](https://doi.org/10.5281/zenodo.25569848) ([GitHub release `v0.1.0`](https://github.com/sunriseinspb/before-the-prompt/releases/tag/v0.1.0))
- **Zenodo preprint (position paper, 26-source bibliography):** [`10.5281/zenodo.25569862`](https://doi.org/10.5281/zenodo.25569862)
- **[YAMIR](https://github.com/sunriseinspb/yamir)** ([live demo](https://sunriseinspb.github.io/yamir/) · [overview](https://yaroslav-dolgov.ru/systems/yamir)) — local-first dashboard for Apple Health, wearables, and bedroom CO₂ built around `HonestGap` (`missing != 0`).
- **[Alma](https://yaroslav-dolgov.ru/systems/alma)** — personal memory environment separating dated impressions from verified facts (`EpistemicClaim`).
- **[Manifesto (EN): "Before the Prompt"](MANIFESTO.md)** · **[Russian web edition](https://yaroslav-dolgov.ru/article/do-prompta-chya-sleduyushchaya-replika)**
- **[Article: "I'm still thinking, and AI already agrees"](https://yaroslav-dolgov.ru/article/kak-rukovodit-ii-agentom)** (Russian) — origin case from management and autonomous delegation.
- **[Book: "Tasks Are Clear. People Aren't."](https://yaroslav-dolgov.ru/books/zpln)** (Russian) — how premature execution and authority distort human thinking.

## Citation

Machine-readable citation metadata is available in [`CITATION.cff`](CITATION.cff) and [`.zenodo.json`](.zenodo.json). Please cite the software archive (`https://doi.org/10.5281/zenodo.25569848`) for the code and interactive sandbox, and the position paper preprint (`https://doi.org/10.5281/zenodo.25569862`) for the conceptual framework and bibliography.

## Status and honest limits

This is a **reference architecture and conceptual prototype**, not a validated psychometric test or a production safety guarantee. Structural invariants make specific silent failures impossible inside the ledger schema; they do not guarantee wise human judgment or replace independent conversations with people affected by an agent's work.

## License

- **Source code (`epistemic_primitives/`, `tests/`):** [MIT License](LICENSE)
- **Prose, documentation, and sandbox scenarios (`README*.md`, `docs/`):** [CC BY 4.0](LICENSE)

Attribution: Yaroslav Dolgov (`https://yaroslav-dolgov.ru/`).
