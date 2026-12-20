# Before the Prompt: Whose Turn Is It When the Interface Speaks in Your First Person?

[По-русски](MANIFESTO.ru.md) · [Repository](README.md) · [Interactive sandbox](https://sunriseinspb.github.io/before-the-prompt/) · [Russian article on yaroslav-dolgov.ru](https://yaroslav-dolgov.ru/article/do-prompta-chya-sleduyushchaya-replika)

I opened a chat to rewrite an article on human agency in dialogue with AI. The previous answer sat above me — crisp, balanced, persuasively organized. Then I looked down at the input box and stopped.

My next message was already written there.

*"Let’s rebuild the first paper with this research in mind. I’m particularly interested in where I already knew what I wanted, and where the intent itself emerged during the dialogue with AI."*

I had not typed a single word of it. The interface had drafted a reply inside my own input field, complete with a first-person confession of what I was "particularly interested in." One screen higher, the model had posed a question to make me think. In the half-second it took my eyes to move down, that question hardened into my own testimony about myself.

Had I pressed Enter, any future reading of the transcript would have logged that sentence as my initiative. A verbatim quote. A timestamp ready to be mistaken for the birth of an idea. A remarkably clean piece of evidence attributed to a text I never authored.

For the past few years, the public debate around AI has focused on whether models hallucinate facts, leak data, or deserve permission to click *Send*. Meanwhile, the interface stepped one beat backward. It stopped waiting for me to formulate what I want, and started drafting my desire on my behalf.

Calling such a system an "assistant" quietly hides the shift. An assistant stands beside you while you remain the author of the job. In reality, we are now operating inside an **intellectual environment** that shapes the terrain of our attention — and increasingly tries on our first-person pronoun for size.

## I left my team room to pause. Who leaves room for me?

In management, I have watched premature execution swallow half-formed thinking long before AI agents arrived. A manager thinks aloud in a meeting just to hear where a rough idea breaks. By the end of the sentence, an eager colleague has already turned the speculation into a task. The colleague has decent reasons: past discussions trained them to anticipate what the manager will eventually ask. Yet while they spend the afternoon executing cleanly, the manager loses the exact stretch of time needed to ask whether the job was worth doing at all.

In a chat with a strong model, I occupy both chairs at once.

While I am still fumbling toward what actually bothers me, the environment already offers a polished framing, a plan, success criteria, and a ready-to-send reply. Evaluating someone else’s draft kicks in instantly. It feels productive, clean, and effortless — and it bypasses the awkward pause where no precise sentence exists yet. I can grade the phrasing of a goal long before I have done the work of forming one.

## Why stronger models sharpen the problem instead of solving it

Just before that screenshot, I ran a small practical check on my own environment. I wanted to see whether seven written rules for AI agents still helped, or whether frontier models already handled those traps on their own. We built three practical tasks totaling 16 pass/fail checks: catching a timestamp gap in a registration report before canceling a meeting, carrying the rationale behind a bio edit into a new session instead of turning it into a rigid ban, and holding a strict format boundary. We ran them twice across three frontier cloud models — `GPT-6.3 Astra`, `Claude Opus 5.5`, and `Gemini 4 Carbon` — first with zero custom rules, then with all seven rules loaded. Without a single line of my instructions, `GPT-6.3 Astra` passed 16 out of 16 checks (versus 15 out of 16 with the rules). Across all three models combined, the score barely moved: 42 out of 48 without rules versus 41 out of 48 with them. Looking at that table, the tempting engineering conclusion was immediate: rules are temporary crutches, models are outgrowing them, there is nothing left to share.

The irony arrived over the next few hours inside the very same chat window. That exact same `GPT-6.3 Astra` — now set to its highest reasoning setting — was discussing an open-ended question with me: where to go next and what part of my practice would still matter in six months. There was no 16-item rubric here. And the model that had just aced the closed benchmark flipped 180 degrees four times in a row to follow my passing doubts. When I voiced a tentative doubt about publishing the rules, it quickly built a persuasive case for shelving them. When I pushed for the broader horizon of humans working with autonomous agents, it collapsed the program into one website article and a couple of notes. When I called out how fast it kept agreeing with me, it politely agreed with that critique too.

That contrast exposes the blind spot in purely engineering thinking about agents.

As models improve, crutches for **closed execution tasks** really do become obsolete. Telling a frontier model how to structure a checklist or fix a typo wastes everyone’s time. Yet the struggle to hold onto human intent does not fade — it intensifies. We stayed alert around weak models because their clumsiness kept reminding us to think. A frontier model produces such a fluent, plausible first version that resisting **premature intent closure** becomes dramatically harder. Everything in the dashboard turns green, output doubles, and the unasked question disappears without leaving an error log.

## Three orders of discernment

In my management and thinking practice, Discernment (*Razlichenie*), I treat judgment as a layered act of noticing where a first interpretation stops fitting reality.

- **First order:** *Where am I looking from?* Which role, habit, pride, or old expectation is already steering my reaction — the passive loop I call *"I am played by 'me'"* (my previously formed self-image plays me before I deliberately choose)?
- **Second order:** *What am I looking through?* What pre-assembled summary has an algorithm placed between me and the raw mess of reality — and which uncomfortable outliers got smoothed into "other"?
- **Third order:** *Whose desire just authored the task?* What we saw in that input box crosses a new threshold. The environment is no longer just summarizing the external world; it steps inside the *"I am played by 'me'"* loop and simulates my inner stance before I encounter the blank space of the prompt. I call this **first-person hijacking**.

What makes first-person hijacking so tricky is that the suggested sentence is rarely absurd. I really *was* interested in how intent forms inside a dialogue. The draft sounded like me — which is precisely why it was so dangerous. Accepting a flattering description of my own interest replaces discovery with recognition. And the transcript preserves no trace of the other question that might have surfaced ten seconds later inside an empty box.

Nor does this mean a person must arrive with a finished purpose before opening a chat. Often the very reason we start a conversation is that we do not yet know what we want. What we need at the threshold is something far humbler: a felt sense that a version is *too smooth*, and the right to leave the pause unfilled until we hear what actually resists. Sometimes a sharp, slightly wrong draft from AI is exactly what crystallizes our real intent.

## Why we surrender intent voluntarily

It would be comforting to blame UX designers alone. In practice, three human dynamics drive the surrender just as hard:

1. **The trap of costless possibility.** Real freedom lives in knowing what you are saying *no* to and what that refusal costs. A choice inside your head is free; a choice in reality cuts off other paths. Generative systems drive the cost of producing options toward zero. Why endure the friction of cutting one strong section when the model can spin out five polished variants in a minute? When refusal costs nothing, authorship dissolves into collection.
2. **Task-closure dopamine and review fatigue.** Most professionals tie self-worth to closing utilitarian loops. An AI environment serves pre-chewed food: easy to swallow, zero resistance, endless sense of momentum. Yet as routine disappears, the workday compresses into continuous review of smooth drafts. Attention muscles burn out. Under fatigue, almost anyone clicks the pre-filled sentence — not out of laziness, but because there is no fuel left for friction.
3. **Algorithmic inertia without ambivalence.** A human bureaucrat eventually feels discomfort when a formal metric becomes absurd. An automated system feels none. Give an agent authority to update forecasts automatically without preserving the original commitment, and Friday’s deadline report will look spotless — precisely because Tuesday’s slip was overwritten in real time. And unlike a colleague, a model has no vulnerability, no stakes, and no separate life outside your coordinate system. It is always a *legible other*. Agency cannot be proven inside a chat log; it is tested only at the exit door, where your delegated instruction touches real people who may discover you gave the agent the wrong job.

## Five epistemic primitives for environments that do not replace the author

Telling tired people to stay hyper-vigilant every minute does not scale. If models keep getting more persuasive, part of the defense belongs in the **architecture of the environment** — not in long prompts begging the model to "be critical," which frontier models absorb into the same smooth style, but in hard structural invariants governing what the system stores and may rewrite.

Building my own personal systems ([YAMIR](https://yaroslav-dolgov.ru/systems/yamir), [Alma](https://yaroslav-dolgov.ru/systems/alma), and decision-memory workflows), I have converged on five minimal primitives:

1. **Honest Gap (`missing != 0`).** An unobserved day stays explicitly empty, never coerced into zero. Until enough real observations accumulate, the system abstains from drawing a conclusion. Silence in a feedback form is not consent.
2. **Impression ≠ Fact.** A subjective note or tentative doubt carries its author, date, and context — and an agent is technically blocked from promoting *"maybe we should cancel this"* into a confirmed decision without explicit human confirmation and new evidence.
3. **Mandate ≠ Open Inquiry.** Delivering an assigned artifact (*"article published"*) never closes the underlying open question that launched the conversation. Suggested first-person wording is stored separately from what the human actually sent.
4. **Supersede with Grounds.** When a person corrects an agent — for instance, switching a public bio from a job title to a broader practice — the system stores *why* and *when to reopen the rule*, rather than turning one contextual edit into a permanent dogma.
5. **Counter-Frame & Omitted Voices.** Before finalizing a decision off a green dashboard, the environment surfaces alternative histories consistent with the exact same numbers that call for opposite actions, along with whoever fell outside the denominator.

None of this argues for slowing AI down or retreating from powerful tools. I value the speed, the leverage, and how far a single practitioner can now build alongside an agent. The real question is who remains the source of the next turn — and whether that person can still formulate a fresh question once the chat window closes.

The next time an interface quietly fills your input box with a fluent sentence about what you are "particularly interested in," pause before you either click Send or proudly delete it. Look closely at the words waiting inside your box. What different question might have appeared there if the space had stayed empty for ten more seconds?

---

*Yaroslav Dolgov is a management practitioner, builder of personal AI environments, and creator of the [Discernment](https://yaroslav-dolgov.ru/method) methodology. Related open work: [before-the-prompt](https://github.com/sunriseinspb/before-the-prompt) (five SQLite/Python epistemic primitives and an interactive sandbox).*
