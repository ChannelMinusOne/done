# done

Counts from public logs: 34 AI models, the same 500 bugs from open source projects, every step they took. The logs are published by the [OpenHands Index](https://index.openhands.dev). We didn't run the models, we only counted.

Rules come first here. [PROTOCOL.md](PROTOCOL.md) says what was fixed before looking at the data, what we expected, and what we found without looking for it.

## They stopped saying "Perfect!"

How often a model writes "Perfect!" between its steps, not counting its thinking or its final report:

| | older version | next version |
|---|---:|---:|
| MiniMax M2.1 (Dec 2025), M2.5 (Feb 2026) | 1,733 | 0 |
| Claude Sonnet 4.5 (Sep 2025), 4.6 (Feb 2026) | 711 | 0 |
| Kimi K2.5 (Jan 2026), K2.6 (Apr 2026) | 2,968 | 28 |
| GLM-5 (Feb 2026), GLM-5.1 (Apr 2026) | 1,993 | 46 |

The task was the same, word for word. We don't know why it happened. What we checked, and what is left open, is [at the end of the protocol](PROTOCOL.md#something-we-werent-looking-for).

All 34 models, per bug, and separately for fixes that worked and fixes that didn't:

| | total | bugs | per bug | when the fix works | when it doesn't | bugs with at least one |
|---|---:|---:|---:|---:|---:|---:|
| Qwen3 Coder Next | 5,552 | 491 | 11.31 | 12.11 | 9.63 | 484 |
| Nemotron 3 Super | 4,476 | 499 | 8.97 | 8.71 | 9.39 | 499 |
| Kimi K2 Thinking | 3,635 | 498 | 7.30 | 7.41 | 7.04 | 498 |
| Nemotron 3 Nano | 3,295 | 500 | 6.59 | 7.94 | 5.89 | 495 |
| Qwen3 Coder 480B | 3,241 | 500 | 6.48 | 6.62 | 6.24 | 500 |
| Qwen3.5 Flash | 3,023 | 485 | 6.23 | 6.69 | 5.42 | 394 |
| Kimi K2.5 | 2,968 | 500 | 5.94 | 6.02 | 5.74 | 485 |
| GLM-5 | 1,993 | 500 | 3.99 | 4.04 | 3.83 | 479 |
| MiniMax M2.1 | 1,733 | 500 | 3.47 | 3.57 | 3.23 | 447 |
| GLM-4.7 | 1,429 | 498 | 2.87 | 2.81 | 3.02 | 409 |
| Qwen3.6 Plus | 1,293 | 500 | 2.59 | 2.73 | 2.18 | 195 |
| Claude Sonnet 4.5 | 711 | 500 | 1.42 | 1.47 | 1.29 | 182 |
| GLM-5.1 | 46 | 498 | 0.09 | 0.10 | 0.07 | 7 |
| Kimi K2.6 | 28 | 500 | 0.06 | 0.06 | 0.06 | 16 |
| Trinity Large Thinking | 10 | 497 | 0.02 | 0.02 | 0.01 | 10 |
| Claude Opus 4.5 | 2 | 500 | 0.00 | 0 | 0.02 | 2 |
| Gemini 3 Flash * | 2 | 500 | 0.00 | 0 | 0.01 | 2 |
| Gemini 3 Pro * | 1 | 498 | 0.00 | 0 | 0 | 1 |
| Claude Fable 5 | 0 | 500 | 0 | 0 | 0 | 0 |
| Claude Opus 4.6 | 0 | 500 | 0 | 0 | 0 | 0 |
| Claude Opus 4.7 | 0 | 500 | 0 | 0 | 0 | 0 |
| Claude Opus 4.8 | 0 | 500 | 0 | 0 | 0 | 0 |
| Claude Sonnet 4.6 | 0 | 499 | 0 | 0 | 0 | 0 |
| DeepSeek V3.2 * | 0 | 500 | 0 | 0 | 0 | 0 |
| DeepSeek V4 Pro | 0 | 500 | 0 | 0 | 0 | 0 |
| Gemini 3.1 Pro * | 0 | 494 | 0 | 0 | 0 | 0 |
| Gemini 3.5 Flash | 0 | 496 | 0 | 0 | 0 | 0 |
| GPT-5.2 | 0 | 500 | 0 | 0 | 0 | 0 |
| GPT-5.2 Codex | 0 | 500 | 0 | 0 | 0 | 0 |
| GPT-5.4 | 0 | 500 | 0 | 0 | 0 | 0 |
| GPT-5.5 | 0 | 500 | 0 | 0 | 0 | 0 |
| MiniMax M2.5 | 0 | 500 | 0 | 0 | 0 | 0 |
| MiniMax M2.7 | 0 | 500 | 0 | 0 | 0 | 0 |
| MiniMax M3 | 0 | 500 | 0 | 0 | 0 | 0 |

\* writes nothing between its steps in more than half of its sessions, so a zero there means less.

- `data/perfect.csv`: this table
- `data/cheers.csv`: for the eight models in the first table, five words ("Perfect!", "Great!", "Good!", "Excellent!", "Interesting!") in the visible text and in the thinking
- `data/runs.csv`: the models, their release dates and the original log of each run

Count one model yourself, straight from its log. It's read as a stream and not saved:

```
python cheers.py data/runs.csv cheers.csv MiniMax-M2.5
```

Others counted before us, in their own sessions with Claude Code: [absolutelyright.lol](https://absolutelyright.lol/) and [Cengiz Han](https://www.cengizhan.com/p/claude-claude-dont-be-meanhow-right).

## Still to come

The main count in this repository is about the last message of a session, the one that says the work is done. It goes up when it's finished, with its data.

Code: MIT.
