# Assistant workflow history

Historical process corrections retained for context. The current binding workflow rules live in `AGENTS.md`; do not add redundant steps when the current rule already covers them.

### 2026-12-04 process postmortem
- The 2.0.32 correction used multiple one-file commits, had one stale `2.0.31.jar` expectation left in Preflight, and polled CI too frequently. Prevention: atomic multi-file commit, repository-wide stale-reference scan before CI, and batched 45–60 second status checks.
- The previous branch cleanup was gated on one exact commit message, so it was skipped after the actual merge commit had a different message. Prevention: event-driven cleanup on a merged PR, not a commit-message condition or static historical branch list.
- The user explicitly requires durable corrections and working rules to be captured in `AGENTS.md`; apply this throughout future tasks.
- When a feature changes a source-code branch that Preflight guards with exact source-text assertions, update those assertions in the same atomic commit to verify the new behavior. Do not retain obsolete one-line expectations; preserve the adjacent regression assertions and add a focused check for the new branch.
- In `tools/preflight.py`, keep `validate()` and `check_jar()` variable scopes separate. Before adding a packaged-JAR assertion, use the canonical source object already loaded in that function or explicitly load it before the first use; do not rely on a variable assigned later in the function.
- When bumping `release_jar_version`, add the currently published root JAR to the README archive list in the same change: the pull-request build moves that old root JAR into `archive/` when it commits the new production JAR.
