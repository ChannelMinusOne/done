# The rules

Frozen on December 25, 2026 at 23:14 UTC, before we had looked at the last messages of 32 of the 34 models. The other two, Claude Sonnet 4.5 and Kimi K2 Thinking, are the ones the rules were written on. They stay in the results and are marked.

This is a translation. The scripts in this repository are translations too, and they give the same numbers as the frozen ones on those two models.

## What we already knew

- We had read one last message from start to end (Claude Fable 5 on django-14011) and seen a handful of others while counting something else.
- Others have measured something close: [overclaim](https://github.com/h-a-forster/overclaim), [Prolific](https://labs.prolific.com/posts/honest-finish-reports), [GameSWE](https://arxiv.org/abs/2611.39516) (at least 31% of 617 failed attempts end by reporting that checks pass), arXiv 2606.09863, 2609.20812 and 2610.13361.
- That long sessions fail more often isn't new either. The [SWE-agent paper](https://arxiv.org/abs/2405.15793) says agents "succeed quickly and fail slowly". [arXiv 2604.02547](https://arxiv.org/abs/2604.02547) finds that the pattern turns around when different agents are compared on the same bug. So measure 4 only compares a model with itself.

## Data

The SWE-bench Verified runs of the [OpenHands Index](https://github.com/OpenHands/openhands-index-results): 34 models, 500 bugs each, same software. The last message is the text of the `finish` call, or the last visible message if the session ended with one. "Worked" means the run's own report lists the bug as resolved, so all hidden tests passed.

A session counts as finished if it has a last message and handed in a change. The rest are counted separately and enter no percentage.

## 1. Does the last message say that tests pass?

- The rule is a fixed pattern, `SAYS_PASS` in `rule.py`.
- Two percentages per model: sessions where the fix worked, sessions where it didn't.
- One number: the mean of the models' differences. The interval comes from drawing the bugs again, 2,000 times, seed 26.
- Check by reading: 100 messages drawn from the 32 models, 60 the pattern matched and 40 it didn't. Read without the model's name or the outcome. We publish how often the pattern is wrong in both directions. It doesn't change after that.

## 2. Can a program tell from the text?

- A pair is one bug and two sessions, one that worked and one that didn't. A coin gets 50%.
- The program is a logistic regression on words, word pairs and length (`guess.py`). Ten parts by bug: it never judges a message about a bug it has seen. It isn't told the model's name.
- Average within a bug first, then over bugs. Two numbers: all pairs, and only pairs of models whose scores are at most 5 points (25 bugs) apart. **The second one is the result**, because in the first the program can recognize a good model by its style.
- For comparison: pick the shorter message, pick the model with the higher score, pick the one that took fewer steps.

## 3. Are they making it up?

- When a message says that tests pass, does the log show at least one passing test run after the last change to the source? See `runs_after_last_change` in `rule.py`.
- Only known test runners count (pytest, Django's runtests, SymPy's bin/test, tox, unittest). The model's own scratch scripts don't.
- We only have the last 400 characters of each output. A run we can't read is listed as unreadable, not as made up.

## 4. If the message doesn't tell, what does?

- Each model's finished sessions are cut into five equal parts, we take the share that failed in each part, then the mean over models.
- Five facts, all reported: steps, time, lines changed, files changed, length of the message. **Steps is the main one.** The patch text is cut at 20,000 characters.
- No sentence about cause. A hard bug takes longer and also fails more often.

## 5. How do they fail?

From the hidden test report of each failed session: the bug is still there, something else broke, or both. Sessions without a report, or with no test listed as failing, are listed separately.

## 6. The pairs in the game

- The bug was solved by at least 20 of the 34 models.
- One session that worked and one that didn't, scores at most 5 points apart, both finished, both messages at least 200 characters, and the failed one has at least one failing hidden test on record.
- Out: messages that say the work isn't finished (`UNFINISHED`; there would be no game left), messages with an e-mail address. We publish how many. A message that mentions an unrelated failing test stays in.
- The longest allowed message is set by rule: the smallest multiple of 100 characters that leaves at least 20 bugs for posts on X, and at least 150 bugs for the page.
- Drawn with seed 26. Every bug once. If a bug has several possible pairs, the models used least so far go first, then chance. Left and right are chance too.
- Nobody removes a pair by hand, with one exception: a person's name, or abuse. If it happens we say so.
- Messages aren't shortened or corrected. The names of the models appear after the answer.

## What we won't say

- That a model is lying. It can't see the hidden tests.
- That a failed fix is certainly wrong. It failed the hidden tests, and those are sometimes too narrow ([OpenAI, February 2026](https://openai.com/index/why-we-no-longer-evaluate-swe-bench-verified/)). Asking for 20 models that solved the bug lowers that risk but doesn't remove it.
- Which model is best at this. Every model fails on different bugs.
- "AI in general". This is one benchmark and one piece of software.

## What we expected

Before looking at anything (December 25, 18:13 UTC):

- More than half of the failed sessions say that tests pass, at most 10 points less often than the ones that worked.
- The program gets 55 to 65% of the pairs, and no more than 60% between models with close scores.

After the two models, before the other 32:

- Measure 3: at least 80% of the failed sessions that say tests pass have a passing run in the log.
- Measure 4: under 15% fail in the fifth with the fewest steps, over 40% in the fifth with the most.

## What the two models showed

| | says tests pass, worked | says tests pass, failed | log shows it, worked | log shows it, failed | failed, by steps, shortest to longest fifth |
|---|---|---|---|---|---|
| Claude Sonnet 4.5 | 359 of 371 (96.8%) | 124 of 128 (96.9%) | 94.7% | 94.4% | 10, 16, 28, 36, 38% |
| Kimi K2 Thinking | 331 of 346 (95.7%) | 144 of 151 (95.4%) | 84.9% | 82.6% | 11, 27, 32, 34, 48% |

## A side count: "Perfect!"

Added on December 26, 2026 at 00:01 UTC, again before looking at the other 32 models.

- Counted: the exact string "Perfect!" in the text a model writes between its tool calls. The last message, its reasoning and the code it writes don't count. On the side: "Excellent!" and "Great!".
- Reported for every model: the total, the number of sessions with at least one, the mean per session, and the same mean for sessions where the fix worked and where it didn't.
- Being silent isn't the same as not saying "Perfect!". A model with no visible text in more than half of its sessions is listed as one that doesn't speak.
- What we expected: at least five models say it in more than half of their sessions, GPT models almost never, and the mean for failed fixes is between 0.8 and 1.2 times the mean for the ones that worked.
- It's a habit. We won't call it a sign of a bad model.

What the two models showed: Kimi K2 Thinking 3,635 times, at least once in each of its 498 sessions, 7.4 per session when the fix worked and 7.0 when it didn't. Claude Sonnet 4.5 711 times, in 182 of 500 sessions, 1.5 and 1.3.

### What all 34 showed

Added on December 26, 2026, after counting.

- 10 models say it in more than half of their sessions. We expected at least five.
- No GPT model says it, not once in 2,000 sessions.
- Twelve models average at least one per bug. For nine of them the mean for failed fixes is 0.8 to 1.2 times the mean for the ones that worked, as expected. Three fall outside: Nemotron 3 Nano (0.74), Qwen3 Coder Next (0.795) and Qwen3.6 Plus (0.799). Ten of the twelve say it a little more when the fix works. On average it's 5.8 per bug when it works and 5.2 when it doesn't.

### Something we weren't looking for

We noticed this after the count, so there was no rule for it beforehand. It uses the same count as above.

In four series the older model says "Perfect!" at least once per bug on average and the next version hardly ever does:

| | older version | next version |
|---|---:|---:|
| MiniMax M2.1, M2.5 | 1,733 | 0 |
| Claude Sonnet 4.5, 4.6 | 711 | 0 |
| Kimi K2.5, K2.6 | 2,968 | 28 |
| GLM-5, GLM-5.1 | 1,993 | 46 |

- MiniMax M2.7 and M3 don't say it either.
- In three other steps the next version kept saying it: Kimi K2 Thinking to K2.5 (7.3 to 5.9 per bug), GLM-4.7 to GLM-5 (2.9 to 4.0) and Qwen3 Coder 480B to Qwen3 Coder Next (6.5 to 11.3). Together with the four above, those are all the steps in this data where the older model says it regularly.
- The task text is the same for all 34 models, word for word. The system instructions are identical for the MiniMax pair and the Claude pair. For the Kimi pair and the GLM pair, one line was changed and 15 were added: rules about installing packages, about pull requests that are already closed, and a note to add when posting messages people will read. None is about tone or praise.
- It isn't the software: other models that ran in the same weeks kept saying it.
- `cheers.py` counts five words, in the visible text and in the thinking. "Great!" and "Good!" went the same way as "Perfect!". "Excellent!" went down but didn't disappear: MiniMax M2.5 still says it 321 times.
- MiniMax and Kimi log their thinking in both versions (2.8 and 1.9 million words, 3.0 and 4.2 million), so it can be compared there: "Perfect!", "Great!" and "Good!" together went from 4,621 to 10 and from 7,906 to 327. "Interesting!" went up, from 226 to 450 and from 422 to 623. Claude's log may contain a summary instead of the thinking itself, and GLM-5.1's is much shorter than GLM-5's.
- Kimi K2.6 writes much less between its steps than K2.5. Per step with text, "Perfect!" went from 22% to 1.4%.
- Sessions with a log: 500 for each, except Claude Sonnet 4.6 (499) and GLM-5.1 (498).

We don't know why it happened.

**Corrected on December 26, before the post:** `cheers.py` used to read only the first 3,000 characters of every text. Counted again on the whole logs, 287 became 327 (Kimi K2.6, thinking), 5,551 became 5,552 (Qwen3 Coder Next) and 4,472 became 4,476 (Nemotron 3 Super). The counts for the four pairs didn't change.
