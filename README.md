# llm-eval-tool-call-accuracy

Score the tool calls a model made against the calls it should have made.
Works on recorded transcripts, so it runs offline with the standard library only.

For each case it reports:

- **names**: did the model call the right tools?
- **args**: exact match, or `"mode": "subset"` when extra arguments are harmless
- **order**: checked only for cases marked `"ordered": true`
- **extra calls**: tools called that the case did not expect (allowed with `"allow_extra": true`)

A case passes only when every expected call is found with matching arguments,
the order holds if required, and there are no unexpected extras.

## Usage

```
python3 -m toolcalls fixtures/cases.json fixtures/runs.json
python3 -m toolcalls fixtures/cases.json fixtures/runs.json --json
python3 -m toolcalls fixtures/cases.json fixtures/runs.json --min-pass-rate 0.9
```

Exit codes: `0` ok, `1` pass rate below `--min-pass-rate`, `2` unreadable or invalid input.

Cases: `[{"id", "expected": [{"name", "arguments", "mode"}], "ordered", "allow_extra"}]`.
Runs: `[{"id", "calls": [{"name", "arguments"}]}]`. A case with no run is scored as no calls.

## Design notes

- Recorded output is untrusted. Malformed calls, non-object arguments and unknown ids
  are rejected with the offending id in the message; nothing from a run is executed.
- Calls are paired by tool name, preferring an argument match, so one wrong call cannot
  hide a correct call to the same tool that came later.
- Duplicate calls to the same tool need one expected entry each; surplus calls count as extras.

## Validation

```
make validate
```

Runs the unit tests, then the report on the bundled fixtures. The fixtures are six
hand-written cases (3 pass, 3 fail on purpose: wrong order, an unexpected call, a wrong
argument), so the numbers it prints describe the fixtures, not any model.
