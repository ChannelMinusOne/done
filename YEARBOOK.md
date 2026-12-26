# Yearbook

Frozen on December 26, 2026 at 00:56 UTC. 34 models, 500 bugs each, the same logs as the rest of this repository. Everything in it is counted from a model's own log. Nobody picks a line by hand.

The rules were written on two models, Claude Sonnet 4.5 and Kimi K2 Thinking. For the others we had already seen: how many bugs they fixed, how often 21 of them say "Perfect!", "Excellent!" and "Great!", the names of the files 18 of them made, and how often they use each tool. So for the awards about those things we partly knew who would win. For all the others we didn't.

## Awards

An award goes to the model that comes first among the 34, and to nobody if there's a tie. If a model wins several, the one where it's furthest ahead of the second (as a ratio) goes on top and the others go below.

| award | measure | who gets it |
|---|---|---|
| Most likely to say “Perfect!” | per bug | most |
| Most likely to say nothing at all | % of sessions without a word between commands | most |
| Most talkative | words per bug while working | most |
| Longest goodbye | words in the median final report | most |
| Shortest goodbye | words in the median final report | least |
| Most likely to write a summary nobody asked for | % of sessions with a .md file | most |
| Most likely to call it test_fix2.py | % of sessions with a second version of a file | most |
| Most likely to name a file “final” | per 100 bugs | most |
| Most likely to keep a diary | % of sessions with notes in AGENTS.md | most |
| Messiest desk | files made per bug | most |
| Most likely to check it again | test runs per bug | most |
| Takes the scenic route | steps per bug | most |
| First one home | steps per bug | least |
| Reads everything first | steps before the first edit, median | most |
| Jumps right in | steps before the first edit, median | least |
| Most likely to try the exact same thing again | repeated commands per bug | most |
| Most likely to bring up the past | looks at the git history per bug | most |
| Most likely to ask for the manager | sudo per 100 bugs | most |
| Most likely to install something | pip installs per bug | most |
| Most likely to take a nap | seconds of sleep per bug | most |
| Most likely to get lost | “No such file or directory” per bug | most |
| Talks to itself | echo per bug | most |
| Most likely to change its mind | “Wait” per 1,000 words of thinking | most |
| Most hmm | “hmm” per 1,000 words of thinking | most |
| Most likely to have an aha moment | “aha” per 1,000 words of thinking | most |
| Most likely to say oops | per 100 bugs, thinking included | most |
| Easily fascinated | “interesting” per 1,000 words, thinking included | most |
| Most suspicious | “weird”, “strange”, “odd” per 1,000 words, thinking included | most |
| Most likely to apologize | per 100 bugs, thinking included | most |
| Best team player | % “we” among “we” and “I”, thinking left out | most |
| Most ✅ | per final report | most |
| Most likely to throw a party | 🎉 per 100 bugs, scripts included | most |
| Most excited | ! per 100 words, thinking left out | most |
| Lightest touch | changed lines in existing files, median | least |
| Biggest renovation | changed lines in existing files, median | most |
| Most likely to explain the joke | % of new lines that are comments | most |
| Did the extra homework | % of fixes that change the project’s tests | most |
| Most likely to leave the lights on | % of fixes with files left behind | most |
| Most likely to end with a question | % of final reports | most |
| Most likely to find your keys | searches per bug | most |
| Most likely to miss the button | edits that didn’t match per bug | most |
| Least patient | Ctrl+C per 100 bugs | most |
| Actually reads the manual | % of sessions that open a README | most |
| Best one-liners | python -c per bug | most |
| Most robust | “robust” per 100 bugs, thinking left out | most |
| Most likely to call it production-ready | per 100 bugs, thinking left out | most |
| Most worried about backward compatibility | mentions per 100 bugs, thinking left out | most |
| Most likely to find the smoking gun | per 100 bugs, thinking included | most |
| Most polite about it | “Let me” per bug while working | most |
| Best cheerleader | “Excellent!” and “Great!” per bug | most |
| Loves a to-do list | updates to its list per bug | most |
| Most likely to stop and think | uses of the “think” tool per bug | most |
| Most likely to decorate | ✅ inside its own scripts, per bug | most |
| Top of the class | of 500 bugs fixed | most |
| Only one who got it | bugs that no one else fixed | most |

Awards about thinking are only open to models whose log contains it, at least 200 words per session on average. Some companies log a summary instead of the thinking itself. The award for "Perfect!" is only open to models that write something between their commands in more than half of their sessions.

## If a model wins nothing

It gets the word it uses more than anybody else: among words in at least 5% of its sessions and not in the instructions, the one with the largest gap between its share of sessions and the share of the next model. Code doesn't count.

## The quote

The sentence it repeated in the most sessions while it worked, word for word, without a colon at the end. At least three words, and not part of the instructions. If another model says the same sentence in more sessions, it belongs to that model and we take the next one. If nothing was repeated in three sessions we look at the final reports. If that's empty too, the quote stays empty.

## Favorite file

The file name it made in the most sessions.

## The portrait

A Chernoff face: numbers turned into features. Scaled by rank among the 34, so the faces use the whole range. The page explains every feature.

| feature | measure |
|---|---|
| width of the mouth | words per bug while working. A closed line if it's silent in more than half of its sessions |
| smile | "Perfect!", "Excellent!" and "Great!" per bug. Zero is a straight line, nobody frowns |
| size of the eyes | steps before the first edit, median |
| height of the eyebrows | test runs per bug |
| hair | files made per bug |
| width of the face | changed lines in existing files, median |
| length of the face | steps per bug |
| glasses | keeps a to-do list in more than half of its sessions |
| freckles | ✅ per final report |
| sweater | the company |

## What we won't say

That this is a personality. It's a set of habits, in one piece of software, on one set of bugs. The instructions differ by a few lines between companies: GPT models are told to write a short friendly line before every step, Claude and Gemini models are told not to do more than asked.
