# Grounded or not

A Python CLI that checks whether a support answer’s claims appear in a policy and returns a JSON verdict with the matching policy text and line number. Requires Python 3.9 or newer and uses only the standard library.

## Run it

Run all three original examples from the repository folder.

```sh
python checker.py --demo
```

Check your own UTF-8 text files or run the tests.

```sh
python checker.py reference.txt answer.txt
python -m unittest -v
```

The examples cover a fully supported answer, an invented cash refund, and a mixed answer with a correct deposit and an invented free rental. Each case includes the expected verdicts in [examples.json](examples.json).

## How it works

The checker treats each sentence, semicolon-delimited statement, and list item as a claim. It handles bulleted and numbered lines and skips text ending in a question mark. It matches whole statements after normalizing case, whitespace, apostrophes, and terminal periods or exclamation points. A match returns `supported` with the first matching policy statement and its 1-based line number. An `unsupported` verdict means the checker found no direct match.

The whole-statement rule preserves wording that can change the meaning of a claim, including amounts, negation, and conditions in the same statement. For example, “Staff can waive the fee” is too broad if the policy allows it only when the venue closes early.

## Limitations and next step

A correct paraphrase such as “A new key costs $8” can be flagged when the policy says “Replacement keys cost $8.” Hard-wrapped lines, abbreviations, and conditions shared across sentences or list items can also give misleading results. Put each policy rule and its conditions together on one line where possible. The checker reports one verdict for a compound sentence without a recognized boundary.

With more time, I’d add an entailment step for candidate policy passages and evaluate it on paired examples of correct paraphrases and near-misses involving prices, negation, and exceptions.
