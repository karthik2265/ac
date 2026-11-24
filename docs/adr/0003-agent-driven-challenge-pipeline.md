# ADR 0003: Agent-Driven Challenge Pipeline via GitHub Issues

**Status:** Accepted

## Context

Challenges need to grow over time. The options were a human-authored admin UI, a manual seed-script workflow, or an automated agent pipeline.

The platform already uses Claude Code agents triggered by `ready-for-agent` GitHub Issue labels (all prototype issues were built this way). The challenge content problem — find an array-language-appropriate problem, adapt its description, write q/kdb+ test cases — is exactly the kind of research-and-transform task a language model handles well.

## Decision

Challenge authoring is split across two agents and one human gate:

1. **Scout Agent** — finds candidate problems on external platforms (LeetCode, etc.), adapts them for array languages, and opens a GitHub Issue using a strict Markdown template. The template includes a fenced `json` block for test cases.
2. **Human review** — a maintainer reads the issue, verifies the test cases are correct q expressions, and applies the `ready-for-agent` label.
3. **Builder Agent** — watches for `ready-for-agent` issues, calls `POST /api/admin/challenges` (API-key protected), and the challenge + test cases are written to Postgres.

The `points` value is set per-challenge by the Scout Agent in the issue template (defaulting to Easy=1 / Medium=2 / Hard=3), so the application never needs to know the difficulty-to-points formula.

## Alternatives Considered

- **Admin UI (CRUD behind auth guard):** Enables adding challenges without a redeploy, but is significant frontend + backend scope and still requires a human to write the content.
- **Alembic data migrations per challenge:** Fully auditable and version-controlled, but every new challenge requires a PR, a CI run, and a deploy — too slow for regular content growth.
- **Fully automated (no human gate):** Removes the review step, but bad test cases would silently award or deny points incorrectly to real users.

## Consequences

- The GitHub Issue template is a contract between the Scout Agent and the Builder Agent. Changes to the template require updating both agents.
- The admin API endpoint (`POST /api/admin/challenges`) must validate the challenge payload carefully — it is the only gate between agent-generated content and the live database.
- Adding test cases to an existing challenge later (e.g. harder hidden cases) follows the same pipeline: a new Issue referencing the challenge slug.
