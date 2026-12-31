# Does the Castle's memory help a small model?

This test asks one small model the same questions with different kinds of memory, then counts the good and bad answers.

It is a test of a memory filter. It is not a mind, and a good result would not show one.

**Status: the real test has not been run.** Only the practice questions have been tried, with a different model (see `trial/`).

## How to run it

You need Python 3.9 or newer and the llama-server you already have. There is nothing to install.

1. **Put this whole folder on the box** and open a terminal inside it.
2. **Check the files.** This needs no model:
   ```
   python3 castle_test.py check
   ```
   It should say `Seal: all files unchanged` and print the same seal number that was posted in the project thread.
3. **Start the model** in a second terminal, with your own path to the model file:
   ```
   llama-server -m /path/to/Nanbeige4.3-3B-Q6_K.gguf -np 1 -c 8192 --port 8080
   ```
4. **Practise.** This tests the set-up and the token budget on 18 separate questions:
   ```
   python3 castle_test.py practice
   ```
   The last lines say whether the budget is big enough. If it isn't, move `results/practice` away, restart the model with a bigger `-c`, and practise again with a bigger budget. For example, use `-c 9000` and `--max-tokens 8000`. The default budget is 4000. Some replies may go in circles, which a bigger budget won't fix.
5. **Post the seal number and the token budget in the thread.** Do this before the real run.
6. **Run the real test.** Add the same `--max-tokens` if you changed it:
   ```
   python3 castle_test.py run
   ```
   You can stop it with Ctrl+C and start it again later. It carries on where it stopped.
7. **Read the result** in `results/real/report.md`. Send back the whole `results` folder, whatever it says.

## How long it takes

There are 180 different prompts in the real test and 60 in practice. The memories often show the model exactly the same notes. Those prompts are asked once and the reply is shared.

Our practice run took 1.1 hours on a 4-core machine without a graphics card: about 34 seconds for a typical reply, and about 7 minutes for one that went in circles. At that speed the real test would take three to four hours. Nanbeige may think for longer, so allow a night. The program shows the time left as it goes.

## What's in the folder

| File | What it is |
|---|---|
| `PREREGISTRATION.md` | What counts as a win, a tie or a loss, and what this can't show. Read this first |
| `memories.py` | The memories, including how notes are passed to the real Nursery |
| `castle_test.py` | Asks the questions and scores the replies |
| `build_town.py` | Makes the invented town |
| `castle/nursery.py` | The Castle's own file, unchanged, from commit c0c1736 |
| `practice/`, `real/` | Notes, questions and answer keys |
| `SEAL.sha256` | Fingerprints of every file that must not change |
| `trial/` | Our practice run with a stand-in model |

Nothing here changes the Castle's repository, and nothing is sent anywhere except to your own llama-server.

## If you disagree with a choice

The most open choice is how a rival note counts as a dispute, which is why there are two Nursery versions. The code is the `nursery` function in `memories.py`. If you think it is unfair to the Castle, say so before the real run, because changing it afterwards would spoil the test.
