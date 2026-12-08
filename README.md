# Zimr

Zimr is a local-first Python CLI that reviews your staged Git changes before you commit. It sends the staged diff to Gemma through Ollama on your machine, prints a short summary, and flags potential bugs.

## Project structure

```text
src/zimr/
├── __init__.py
├── cli.py          # Parses commands and displays reviews or errors
├── git.py          # Reads the staged diff from the current repository
└── reviewer.py     # Builds the prompt and calls the local Ollama API
```

The `zimr` command starts in `cli.py`. To change the review prompt or model, edit `reviewer.py`.

## Example

A customer’s $25 payment fails, then succeeds on retry. Both events have the same payment ID. The store needs to count the successful charge once, even if it receives the success notification twice.

Here’s the relevant part of the staged change in `payments.py`:

```diff
+        payment_id = event["payment_id"]
+        if payment_id in seen_payments:
+            continue
+        seen_payments.add(payment_id)
+
+        if event["status"] != "succeeded":
+            continue
```

```console
$ zimr review
Reviewing staged changes with gemma4:12b...
This change implements a function to aggregate successful payment amounts by customer while ensuring each unique payment ID is only counted once.

**Bug:**
A bug occurs if a payment fails and is later retried with the same `payment_id` but a different (or updated) amount; the current logic skips any subsequent events for a `payment_id` that has already been seen, even if the initial event was a failure.
```

The amount can stay exactly $25. The failed attempt adds the ID to `seen_payments`, so the successful retry contributes $0 to the customer’s total. Moving the status check above `seen_payments.add(payment_id)` lets the retry count and still filters out duplicate success notifications.

## Setup

Install Python 3.9 or newer, Git, and [Ollama](https://ollama.com/download). Start Ollama and download the model Zimr uses:

```bash
ollama pull gemma4:12b
```

Clone this repository. From the `zimr` directory, create a virtual environment and install the CLI:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e .
```

## Usage

With the virtual environment active, open any local Git repository, stage the changes you want reviewed, and run:

```bash
zimr review
```

To see exactly what the model will review, run `git diff --staged`. If you edit a file after staging it, run `git add` again to include those edits in the review.

When the staging area is empty, Zimr prints `No staged changes.` and skips the model call.

### Command reference

| Command | What it does |
| --- | --- |
| `zimr review` | Reviews the staged changes in the current Git repository. |
| `zimr --help` | Shows top-level usage and lists available subcommands. |
| `zimr review --help` | Shows usage and options for the `review` command. |

Both help commands also accept `-h`. You can run them from any directory, even when Ollama is stopped.

## How it works

Zimr reads the output of `git diff --staged` and sends it to Ollama’s chat API at `http://localhost:11434/api/chat`. It uses `gemma4:12b` with thinking disabled and prints the final response. Your diff stays on your machine, and the review leaves your files and staging area untouched.

Model findings can be wrong. Treat each reported bug as something to verify before changing your code.