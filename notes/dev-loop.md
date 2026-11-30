# The development loop

Every step goes through the same loop. Since 2026-11-30 the agent does all
the git work (the teacher's computer needs git set up); the teacher reviews
and decides. Nothing reaches `main` without the teacher's approval in the
chat.

## The standard loop

**1. Agent builds and runs.** On a branch `step-NN-name` (or `fix-short-name`)
the agent writes the code, then runs, in its own workspace:

```
python -m pytest
python run_all.py
```

It commits the code **and** the outputs (check reports, figures, results,
processed data), pushes the branch and opens a pull request (PR). The PR
description says what to check, with links.

**2. Teacher reviews on GitHub.** Open the PR, tab **Files changed**:

- Read the check reports `checks/NN_name.md`. Click **...** then **View file**
  to see a report rendered, with its figures. Compare EXPECT with SEE.
- Look at the code and the diff of the outputs: a changed report means
  changed results.
- Ask questions or request changes in the chat. The agent pushes fixes to
  the same branch and says what changed.

**3. Teacher approves in the chat**, e.g. "PR 5 approved, merge". Approval is
for that PR only.

**4. Agent merges** with a merge commit.

**5. Teacher cleans up on GitHub** (the agent's workspace is not allowed to
delete branches or create tags):

- On the PR page, click **Delete branch**.
- For a step (not a fix), tag the verified state: the repository's
  **Releases**, then **Draft a new release**, then **Choose a tag**: type
  `verified-NN-name`, target `main`, title the same, then
  **Publish release**.

To go back to a verified state in a lecture: on GitHub choose the tag in the
branch menu (**Tags**), or with git: `git switch --detach verified-NN-name`
(and `git switch main` to return).

## Running it yourself (optional, no git needed)

To check that the outputs come out the same on your computer: on GitHub,
choose the branch, click **Code** then **Download ZIP**, unzip it, and in
**PY** (Anaconda Prompt) go to the unzipped folder:

```
conda activate elec
pip install -r requirements.txt
python -m pytest
python run_all.py
```

The reports in `checks/` should then be the same as in the PR. Nothing you
change in the ZIP copy goes anywhere; tell the agent in the chat what you saw.

## Steps that download new data

The agent's workspace cannot reach ENTSO-E. When a step needs new data:

1. Download the branch as a ZIP (above) and copy your `.env` into the
   unzipped folder.
2. In **PY**, in that folder:

   ```
   conda activate elec
   python run_all.py --fetch
   ```

3. Attach the new files from `data/raw/` (the PR says which) and
   `checks/01_fetch.md` to the chat. The agent commits them to the branch.

Files already in `data/raw/` are never downloaded again, so only the new
ones are fetched.

## First-time setup (once per computer)

Get the project: on GitHub, **Code** then **Download ZIP**, and unzip it
(or, with git: `git clone https://github.com/koivumat/elec-demo.git`).

In **PY**, go to the project folder (`cd` to it), then create the
environment:

```
conda create -n elec python=3.13 -y
conda activate elec
pip install -r requirements.txt
copy .env.example .env
notepad .env
```

In Notepad, replace `your-token-here` with your ENTSO-E token and save. (Or
copy an existing `.env` from another project into this folder.) The file
`.env` is never committed; git ignores it.

Then check everything with:

```
python run_all.py --steps 00
```

and read `checks/00_setup_check.md`. Every row should say OK.

### Without Anaconda: python.org and a .venv

Install Python 3.13 from python.org, then in a terminal in the project folder:

```
py -3.13 -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

On macOS or Linux use `python3.13 -m venv .venv` and `source .venv/bin/activate`.
After that, everything is the same, with `.venv\Scripts\activate` in place of
`conda activate elec`.

## The earlier loop (teacher runs git), for when git works again

Steps 00-03 used this loop: the teacher checked out the branch
(`git switch step-NN-name`, `git pull`), ran the tests and
`python run_all.py`, committed changed outputs, merged on GitHub, then
deleted the branch and tagged (`git tag verified-NN-name`,
`git push origin verified-NN-name`). It is in the git history of this file
(tag `verified-02-03-process-describe`).
