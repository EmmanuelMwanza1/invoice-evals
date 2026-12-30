# Invoice reasoning evaluations

Can a model distinguish a duplicate receipt from two equal payments? This small, offline evaluation tests that question alongside reversals, overpayments, missing information and other invoice cases.

## Run the example

Use Python 3.10 or later. No API key or external package is needed.

```sh
python grade.py demo.jsonl
python -m unittest -v
```

The **handwritten demo** deliberately passes 9 of 12 cases. Its three failures show what the grader can diagnose. These numbers describe the fixture only.

| Case | Error in the demo answer | Expected outcome |
| --- | --- | --- |
| `retry` | Counts a duplicated receipt twice | Paid, zero due |
| `pending` | Treats a pending payment as settled | Open, KES 40 due |
| `excess` | Reverses the sign of a credit | Credit, balance of −12,550 hundredths |

## Evaluate a new set of responses

1. Give the model [the task instructions](prompt.md) and [the 12 synthetic cases](cases.json). Keep the answer key out of the prompt.
2. Save the raw JSON Lines response as `answers.jsonl`. Record the model, date and sampling settings alongside your experiment.
3. Run `python grade.py answers.jsonl --strict`. For a clean comparison, use the same prompt and settings across all runs.

## Scoring

Each case earns one point only when both fields match the [reference answer](reference.json) exactly. A missing answer scores zero. Additional fields, fractional units, booleans and invalid labels fail the schema check. A missing balance field differs from an explicit null.

Duplicate or unknown IDs and malformed JSON make a batch ambiguous, so the command stops with exit code 2. In strict mode, a valid batch with any failed case exits with code 1. A fully correct batch exits with code 0.

The grader checks final outputs. It cannot establish the quality of hidden reasoning. The small, public case set is useful for regression testing, and its score should not be generalized to financial work.
