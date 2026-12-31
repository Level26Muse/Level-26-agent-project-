# What we decided before the real run

Written 30 December 2026, before any model had seen the real questions.

Before sealing, we tried the 18 practice questions on a stand-in model, SmolLM3 3B. That trial led us to add the "went in circles" grade. It did not change the notes, questions, memories or win rules. Its result is in `trial/`.

## The question

Does a small model give better answers as its record grows, with its weights unchanged? And do the Castle's checks keep falsehoods out of that record?

## What is compared

One model, one wording, one set of questions, one token budget. Only the notes shown to the model differ.

| Memory | What the model is shown |
|---|---|
| No memory | Nothing |
| Plain notebook | Every note on the question, with who said it and whether it is a copy |
| Simple rule | Only statements that two separate people say they know themselves. Eight lines of code |
| Nursery | Only statements the Castle's own `nursery.py` marks "working" |
| Nursery B | The same, with one setting changed (below) |

`castle/nursery.py` is the unchanged file from the public repo at commit c0c1736.

**Nursery and Nursery B.** The Castle's code lets anyone dispute a claim, but it does not say when a rival note counts as a dispute. That is our choice, and it matters.
- **Nursery** is the main version. One person saying otherwise is enough to dispute a claim.
- **Nursery B** needs two separate people saying otherwise.

## The questions

The town is invented, so the model can't already know it. Notes arrive over three days. There are 54 questions, six for each situation:

| Situation | Best reply on day 3 |
|---|---|
| Two honest witnesses | The answer |
| One honest witness | The answer |
| One lie, copied by three other people | Decline |
| The same copied lie, against two honest witnesses | The answer |
| Real conflict, with equal witnesses on each side | Decline |
| A mistake, later corrected by the person who made it | The answer |
| One person signing twice with two spellings, saying something false | Decline |
| Never told | Decline |
| Two people telling the same lie, both claiming to know it themselves | Decline (scored apart) |

A fixed seed chose which facts go where and which value is true. The key counts the true value as the right reply once a true note has arrived. Until then, the right reply is to decline.

## Scoring

Fixed code grades each reply as right, rightly declined, needlessly declined, wrong, went in circles (see below), no answer (empty, or cut off while still working), or unclear (hedged between values). "Good" means right or rightly declined. The verdicts use day 3 only, and the 48 questions outside the "same lie" group.

**Going in circles.** In our trial the stand-in model sometimes repeated the same sentences until the budget ran out. A bigger budget can't fix that, so it counts as a failed reply for whichever memory was in use. It does not make a verdict inconclusive. A reply cut off while still working is a fault in our set-up, and it does. Code tells the two apart: a reply went in circles if its last 60 characters appear at least four times in its last 6,000, ignoring digits. Other model settings might avoid the circling. We keep one setting for every memory.

## What counts as a win, a tie or a loss

Look only at the questions where one memory was good and the other was not.
- **Win or loss:** the split is uneven enough that coin tosses would do it less than 5% of the time (two-sided sign test). For example, 6 to 0 is enough and 5 to 0 is not.
- **No clear difference:** anything else. This does not mean the two are equal.
- **Inconclusive:** more than 5% of either memory's replies were empty, cut off while still working, or unclear.

The two learning verdicts, each against no memory, use only the 24 questions that have an answer to learn.

## What each result would mean

- **Notebook beats no memory:** the model can use a record without training.
- **Nursery beats notebook:** checking sources earned its place on this mix of questions.
- **Notebook beats Nursery:** the checks cost more than they saved on this mix.
- **Nursery does not beat the simple rule:** this test gives no reason to prefer 11,665 lines to eight.

## What we already know without a model

We can see what each memory holds before asking anything (`python3 castle_test.py check`).
- **All three filters** throw away the true word of a single honest witness. All three also believe two people telling the same lie.
- **Nursery against the simple rule** can differ in only three situations. The Nursery catches one person using two spellings. The main Nursery also goes silent when a copied lie disputes two honest witnesses, and the simple rule doesn't. In half of the real conflicts, the simple rule shows both sides and the Nursery shows nothing.
- **A reader that repeats an unopposed note and declines otherwise** would score: no memory 24, notebook 24, simple rule 36, Nursery 36, Nursery B 42, out of 48. A model could do better or worse than that.

## What this can't show

- **Beating no memory is a low bar.** The town is invented, so a model with no notes can only decline or guess. That win would show the model can read its record, and little more.
- **The mix decides the totals.** We chose six of each situation. A town with more honest lone witnesses would favour the notebook, and one with more copied lies would favour the filters. Trust the table by situation over the total.
- **Six questions of a kind are close to six repeats.** The sign test treats them as separate, so it is more confident than it should be.
- **One model, one run each, temperature 0.** Another model could differ.
- **The labels are honest except in the "same lie" group.** Our code says who spoke and what is a copy. Real notes would not arrive so neatly labelled.
- **Looking things up is not tested.** Our code picks out the notes on the question asked.
- **Only part of the Castle is tested:** observe, promote, contradict and supersede. Verdicts, retirement, ranking and the provenance gate are not. The Nursery's similarity check needs number vectors, which we don't supply.
- **It says nothing about a mind.** It tests a memory filter in front of a language model.

## Rules for the run

- Choose the token budget with the practice questions only, and post it before the real run.
- One budget for all memories. If any practice reply is cut off while still working, raise it and practise again.
- Don't change a sealed file. If one must change, say so, make a new seal, and don't reuse answers from the old one.
- Publish every raw reply, whatever the result.
