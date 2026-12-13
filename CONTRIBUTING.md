# Contributing

Thanks for helping improve Phloem's agent skills.

## Reporting a problem

If the skill gave an agent wrong or outdated guidance, open an issue with
what the agent was asked, what it did, and what the docs say it should do.

## Changing the skill

This repository is generated from Phloem's own source, where each skill
changes together with the product and its docs. A pull request is welcome:
a maintainer applies it there, and it arrives here with the next export.

1. Fork the repo and make your change under `skills/`.
2. Check every command against the docs at https://phloem.ai/docs.
3. Install PyYAML and run the checks:

   ```bash
   pip install pyyaml
   python3 scripts/check.py
   ```

4. Try the skill in an agent: copy its folder under `skills/` into the agent's skills folder,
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
