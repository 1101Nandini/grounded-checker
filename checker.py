"""Check claim-sized statements against a reference using direct text evidence."""

import argparse
import json
from pathlib import Path
import re


# Claim boundaries are newlines, semicolons, and terminal punctuation followed
# by whitespace. A period inside a decimal (such as 2.5) stays in the claim.
BOUNDARY = re.compile(r"(?<=[.!?])\s+|\s*;\s*")
LIST_MARKER = re.compile(r"^\s*(?:[-*•]|\d+[.)])\s+")


def statements(text):
    """Yield (line number, statement) pairs in input order."""
    for line_number, line in enumerate(text.splitlines(), start=1):
        line = LIST_MARKER.sub("", line, count=1)
        for fragment in BOUNDARY.split(line):
            statement = fragment.strip()
            if statement and not statement.endswith("?"):
                yield line_number, statement


def match_key(statement):
    """Normalize presentation differences while keeping words in order."""
    statement = statement.replace("’", "'").replace("‘", "'")
    return " ".join(statement.rstrip(".!").casefold().split())


def check(reference: str, answer: str) -> list[dict]:
    """Return a verdict and matching reference evidence for each statement."""
    evidence_by_key = {}
    for line, statement in statements(reference):
        key = match_key(statement)
        if key:
            evidence_by_key.setdefault(key, {"line": line, "text": statement})

    results = []
    for _, claim in statements(answer):
        key = match_key(claim)
        if key:
            evidence = evidence_by_key.get(key)
            results.append({
                "claim": claim,
                "verdict": "supported" if evidence is not None else "unsupported",
                "evidence": evidence,
            })
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reference", nargs="?", type=Path, help="UTF-8 reference file")
    parser.add_argument("answer", nargs="?", type=Path, help="UTF-8 answer file")
    parser.add_argument("--demo", action="store_true", help="run the bundled examples")
    args = parser.parse_args()

    try:
        if args.demo:
            if args.reference is not None or args.answer is not None:
                parser.error("--demo takes no file arguments")
            examples = Path(__file__).with_name("examples.json")
            cases = json.loads(examples.read_text(encoding="utf-8"))
            result = [
                {"case": case["name"], "claims": check(case["reference"], case["answer"])}
                for case in cases
            ]
        else:
            if args.reference is None or args.answer is None:
                parser.error("provide both file paths or use --demo")
            result = check(
                args.reference.read_text(encoding="utf-8-sig"),
                args.answer.read_text(encoding="utf-8-sig"),
            )
    except (OSError, UnicodeError) as error:
        parser.error(str(error))

    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
