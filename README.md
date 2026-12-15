# llm-eval-tool-call-accuracy

Score the tool calls a model made against the calls it should have made.
Works on recorded transcripts, so it runs offline with the standard library only.

For each case it reports:

- **name match**: did the model call the right tool?
- **argument match**: exact, or "required keys only" when extra arguments are harmless
- **order**: for cases where one call depends on another
- **extra calls**: tools called that the case did not expect

## Status

Scaffolding. See the commit history for what exists so far.
