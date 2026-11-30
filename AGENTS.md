# Skills

- A skill is `skills/<skill-id>/SKILL.md`; the directory name is the id in
  lowercase kebab-case. Frontmatter `name` is only a display label.
- `description` is the discovery mechanism: name the slash command and the
  concrete task. Keep frontmatter to `name` and `description`; no agent-specific
  fields such as `tools` or `allowed-tools`.
- Put helper files next to `SKILL.md` and reference them from the body.

# Formatting and checks

- Markdown/YAML/JSON: `prettier --write` and `prettier --check`; tables are
  formatted by prettier, never by hand. Keep LF endings, one trailing newline
  and no trailing whitespace.
- Python: `ruff check` and `ruff format --check` must pass.
- Emacs Lisp: the prek `check-elisp-parens` hook checks parentheses with
  `emacs --batch -Q`.
- Hooks are configured in `prek.toml`, generated from `docs/tooling.org`.
  Edit the Org source and tangle it; install with `prek install` and verify
  with `prek run --all-files`. Prerequisites on `PATH`: `prettier`, `ruff`,
  `python3` and `emacs`.

# Commits

- Use Conventional Commits: lowercase description, no trailing period.
- Keep the subject within 50 characters when possible; 72 is the hard limit.
  Wrap the body at 72 characters.
- Wrap code identifiers in backticks in the subject.
- Scope is the skill id when relevant, e.g. `fix(github-activity): ...`;
  omit the scope for repository-wide changes. If a change touches several
  skills, use one primary scope or split the commit.
- Keep one logical change per commit. Do not rewrite published history; check
  publication status before amending. Force-push only on explicit request.
- Show the diff, and push only when explicitly asked.
