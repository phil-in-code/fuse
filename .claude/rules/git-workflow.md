# Git and pull requests

- Work on a scoped branch off an up-to-date `main`, named `<type>/<topic>`: `feat/`, `fix/`,
  `test/`, `docs/`, `chore/`. One concern per branch; when asked for several changes "on separate
  branches", make one branch each.
- Commit messages use Conventional Commits with an optional scope: `feat(user_data): ...`,
  `fix: ...`, `test: ...`, `docs(examples): ...`, `chore: ...`. The body says what changed and why.
- Run `just prepare` (or the equivalent ruff and coverage commands) before committing.
- A user-facing change adds an entry under `## [Unreleased]` in `CHANGELOG.md` in the same branch
  (Keep a Changelog sections; mark breaking changes **Breaking**). Don't bump `VERSION`, create
  tags or push tags unless asked.
- Stage files by name. Never use `git add -A`, `git add .` or `git commit -a`: the working tree can
  hold the maintainer's own untracked or modified files. Never edit, stage, stash, discard or lint
  a file you didn't create or weren't asked to change.
- Push, open PRs, edit other PRs and delete branches only when asked.
- Open every PR against `main`. If a branch builds on another unmerged branch, still target `main`
  and start the description with "Includes #N's commit; merge #N first". Never target the other
  branch: merging into a stale base loses the change.
- PR descriptions have a Summary and a Test plan with what was actually run.
- After the maintainer merges, branches are deleted locally and on `origin` once confirmed merged
  (`git merge-base --is-ancestor <branch> main`).
- Never force-push `main`, rewrite published history, or merge PRs yourself.
