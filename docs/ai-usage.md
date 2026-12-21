# AI usage in Flamenco

Flamenco welcomes contributions made with any LLM, coding agent or other AI tool, including fully AI-generated patches. You can use AI for design, implementation, tests, debugging, documentation and review. There is no model restriction, authorship percentage limit or mandatory AI disclosure.

**You are responsible for the change you submit.** Review the diff, test the result and make sure all required CI checks pass on the latest revision before merging. The [regression test requirements](regression-tests.md) apply equally to every contributor.

## Working with an assistant

1. Give the assistant a concrete task, the relevant files and the behavior you expect. Mention which compositor, layout and settings matter.
2. Read the resulting patch. Check new dependencies, licenses, file paths, shell commands and changes to permissions. Keep private data, API keys and unredacted desktop logs out of prompts and commits.
3. Verify the behavior yourself or through reproducible tests. For a bug, demonstrate the failure on the old code and the fix on the new code. Check that tests still fail if you remove the fix.
4. Run `make check` and the relevant integration or manual checks. Inspect actual results, including skips. A generated summary alone cannot establish that a test ran.
5. In the pull request, describe what changed, how you tested it, and any remaining limitations. Resolve failures and rerun checks after changes.

For example, if an agent edits launcher drag handling, test a normal click, a quick pass over another app, a deliberate drop, and cancellation. Try both grid and list views. A passing folder-model test alone does not exercise pointer input.

Never disable checks, replace failing assertions with unconditional success, or expose credentials to make a build pass. Report infrastructure failures so maintainers can investigate and rerun the affected jobs.
