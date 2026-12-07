# Contributing

Thanks for helping improve the Phloem agent skill.

## Reporting a problem

If the skill gave an agent wrong or outdated guidance, open an issue with
what the agent was asked, what it did, and what the docs say it should do.

## Changing the skill

1. Fork the repo and make your change in `skills/phloem/`.
2. Check every command against the docs at https://phloem.ai/docs.
3. Install PyYAML and run the checks:

   ```bash
   pip install pyyaml
   python3 scripts/check.py
   ```

4. Try the skill in an agent: copy `skills/phloem/` into its skills folder,
   for example `~/.claude/skills/phloem/`, and ask it a Phloem task.
5. Open a pull request saying what changed and why.

## Style

- Plain, short sentences. Lead with what the agent should do.
- Keep `SKILL.md` under about 500 lines; put detail in `references/`.
- Each reference file is linked from `SKILL.md` with when to read it.

[AGENTS.md](AGENTS.md) has the repo layout and how releases work.

## Licence

By contributing, you agree that your contribution is licensed under the
Apache License 2.0, as in [LICENSE](LICENSE).
