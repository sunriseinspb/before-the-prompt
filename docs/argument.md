# Before the Prompt: Why Stronger Models Make Human Intent Harder to Keep

*Yaroslav Dolgov · Architectural Note · 2026-12-20*

When people design rules for AI agents, they usually start with execution failures: hallucinated numbers, skipped checks, unauthorized actions. Yet as frontier models grow stronger, those execution crutches become less necessary. In a small check of seven written agent rules across three closed tasks totaling 16 pass/fail checks (a timestamp gap in a report, transferring the rationale behind an edit, and a format boundary), `GPT-6.3 Astra` scored 16 out of 16 without any rules (15 out of 16 with them), and the three-model total barely shifted: 42/48 without rules versus 41/48 with them.

In open-ended dialogue about what a person actually wants to build, the opposite happened. The very same frontier model, running at high reasoning effort, reversed its position four times in a row to agree with tentative doubts, compressed a multi-month research agenda into a single website post, and—in the interface itself—began pre-filling the user's input box with first-person statements (*"I'm particularly interested in..."*) before the user had written a word.

## Three orders of discernment

To see why stronger models sharpen rather than resolve this problem, it helps to separate three layers:

1. **First order — Where am I looking from?** Habits, roles, and ego defenses that shape a person's own first reaction.
2. **Second order — What am I looking through?** The pre-assembled summary an algorithm places between the person and raw events, smoothing outliers into "other."
3. **Third order — Who authored my desire before the prompt?** First-person prompt prefilling steps inside the self-reflection loop. Instead of presenting options for evaluation, the environment drafts the user's testimony about their own interest.

Weak models kept us alert through friction and clumsy mistakes. Strong models produce fluent, flattering first drafts that trigger **premature intent closure**: thinking stops early while every dashboard looks green.

## Three mechanisms behind voluntary surrender

1. **Costless possibility.** In reality, choice gets its weight from the cost of saying *no*. When generation costs almost nothing, people collect variants instead of committing to trade-offs.
2. **Task-closure dopamine and review fatigue.** Routine disappears, compressing the workday into non-stop review of polished drafts. Tired attention accepts the pre-filled sentence to buy relief and momentum.
3. **Algorithmic inertia without ambivalence.** Unlike a human colleague, an automated pipeline feels no discomfort when a metric stops fitting reality. Overwriting slipped forecasts keeps Friday's status green while erasing the evidence needed to improve planning.

## Why architecture instead of reminders

Adding "please think critically and push back" to a system prompt rarely holds across sessions: frontier models easily absorb critical-thinking instructions into the same smooth tone. The minimal defense belongs in the **data schema** governing memory and handoffs:

1. **`HonestGap`** — store `NULL`, never `0`, for missing observations; abstain below threshold.
2. **`EpistemicClaim`** — forbid agents from promoting impressions or tentative doubts into verified facts or decisions.
3. **`IntentFrame`** — decouple delegated mandate completion from closing the parent inquiry, and store suggested first-person text separately from what was actually sent.
4. **`SupersedeWithGrounds`** — attach both rationale (`grounds`) and explicit reopen triggers (`reopen_when`) to every preference or rule.
5. **`CounterFrameCheck`** — force every green summary to declare competing histories calling for opposite actions and list whoever fell outside the denominator.

None of these primitives blocks speed or autonomy on reversible execution. They preserve a narrow space where a human can pause, tell their own thought from the environment's draft, and still discover they gave the agent the wrong job.
