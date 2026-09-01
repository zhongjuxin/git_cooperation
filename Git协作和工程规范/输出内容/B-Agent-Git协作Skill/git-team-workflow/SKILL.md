---
name: git-team-workflow
description: Apply the team’s Git and engineering workflow when an agent modifies a repository, prepares commits or pull requests, synchronizes branches, resolves conflicts, or handles versions and release records.
metadata:
  short-description: Git协作、提交与发布规范
---

# Git Team Workflow

Use this skill when the task involves repository state, branches, commits, pull requests, merges, conflicts, tags, releases, CHANGELOG, ADR, or recovery.

## Before touching files

1. Read the project’s AGENTS.md, PROJECT_RULES.md, CONTRIBUTING.md and relevant README/architecture documents.
2. Run git status --short, git branch --show-current and git remote -v.
3. If the workspace contains unknown uncommitted, staged or untracked changes, stop and report them. Do not stash, reset, clean, restore, delete, overwrite, or mix them into the task.
4. Confirm the task goal, explicit non-goals, baseline branch, acceptance checks and whether a real device or deployment is in scope.

Project-specific rules and the user’s latest explicit instruction take precedence over this skill. Do not invent a develop branch when the repository does not use one.

## Scope and implementation

- Make the smallest focused change that satisfies the request.
- Preserve existing project structure and toolchain.
- Do not add unrelated refactors, generated artifacts, logs, secrets, credentials, datasets or large binaries.
- When installation, startup, parameters, configuration, public interfaces, directories, deployment, rollback or observable behavior changes, update the affected documentation in the same task.
- When a long-lived architectural choice or a meaningful trade-off appears, propose an ADR before creating one. Do not create an ADR without human confirmation.
- For complex debugging, hardware integration, failed experiments or evidence needed for handoff, use a Development Log; do not turn it into a daily activity diary.

## Validation

Run git diff --check and inspect the final diff. Discover and use the project’s existing lint, typecheck, test, build, shell, YAML or schema commands; do not introduce a new toolchain just to satisfy this skill.

Report only checks that actually ran. If the repository has failures that predate the task, prove they existed before, are unrelated, and that all relevant checks pass before treating them as known failures. For hardware or deployment work, separate offline checks from target-environment validation.

## Commits

A Commit is local history; it is not a Push. Use:

```text
<type>(<scope>): <中文简述>
```

Common types are feat, fix, refactor, test, docs, chore, build, ci, perf and revert.

One Commit represents one logical purpose that can be independently explained, reviewed, verified and reverted. Code, inseparable tests, configuration and necessary documentation may be in the same Commit. Split independent changes; do not split mechanically by file count.

Create a local Commit only when the user explicitly asks for it. Before committing, stage only this task’s paths or hunks and inspect the staged diff. Use the real responsible developer’s Git identity; never impersonate the author with AI, Codex, root or a shared bot identity.

## Branches and pull requests

Follow the project’s branch model. If it uses the team default, ordinary work starts from the latest develop on a short-lived branch:

```text
feat/<short-topic>
fix/<short-topic>
refactor/<short-topic>
test/<short-topic>
docs/<short-topic>
chore/<short-topic>
hotfix/<version-or-issue>
```

Ordinary feature/fix/docs/test/refactor pull requests default to Squash and merge into develop. Explain Squash as compressing the PR’s process commits into one new shared commit; it does not change the final code. Release pull requests follow the project’s release policy and are not automatically squashed.

Push, adding/changing/removing remotes, creating/updating/merging a PR, deleting remote branches, tags, releases, deployment and force-push all require explicit authorization for the current target. A past approval does not carry over to a later task.

If the user authorizes Push but does not identify the remote or target branch, inspect the project rules and tracking configuration. Default only to the current task branch and the project-defined remote when both are unambiguous; otherwise ask before writing remotely. Never infer permission to push main or develop.

## Versions and records

Do not change VERSION or CHANGELOG during ordinary development. This workflow does not use an Unreleased section. When a release is explicitly requested, determine MAJOR.MINOR.PATCH from compatibility:

- PATCH: backward-compatible bug fix;
- MINOR: backward-compatible feature;
- MAJOR: breaking public interface, configuration, protocol, data or usage change.

Then, after confirmation, update the version source and add one user-facing CHANGELOG section for the release. Merging a branch is not a version bump.

Use ADR for durable technical decisions with meaningful alternatives and trade-offs. Use Development Log for investigation evidence and handoff context. Keep these records separate from Commit and CHANGELOG.

## Destructive operations and recovery

Treat reset --hard, clean, restore that discards work, amend/rebase of shared history, force-push, deleting branches/tags/remotes and reinitializing .git as destructive. Do not execute them automatically. Explain the exact target, data that may be lost, and a recovery path, then obtain explicit confirmation.

For an ambiguous request such as “go back to the previous version,” first identify whether “version” means a Commit, Tag or Release and whether history must be preserved. Perform no write operation until the target and reset-versus-revert intent are clear.

For an in-progress merge or rebase, prefer the matching abort command. For an already shared bad commit, prefer revert. If local history moved unexpectedly, inspect reflog and create a recovery branch before attempting further changes.

## References

Read only the reference needed for the current task:

- [Commit and branch decisions](references/commit-and-branch.md) for staging, commit granularity, names and PR/Squash choices.
- [Release records](references/release-records.md) for VERSION, CHANGELOG, ADR and Development Log decisions.
- [Destructive operations](references/destructive-operations.md) for reset, reflog, conflict abort and remote-history recovery.
