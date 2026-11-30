# Agent Skills

Reusable agent skills organized under `skills/`, each in its own self-contained directory.

## Skills

| Skill | Description |
| --- | --- |
| [`socratic`](skills/socratic/SKILL.md) | Examine PRs, design docs, and change summaries through one to three focused plain-language questions, verify answers against evidence, and trace what must follow. Includes question families, calibration cases, an evaluation protocol, and an offline ranking helper. |
| [`audit-state-machines`](skills/audit-state-machines/SKILL.md) | Audit a codebase or subsystem to map local and higher-order state machines and cross-machine seams, prove reachable invalid states or transitions with minimal failing tests, group confirmed bugs into prioritized draft issues, and derive boundary-level architectural remedies. |

[`skills/review-by-questioning/`](skills/review-by-questioning/) remains as a compatibility redirect to [`skills/socratic/`](skills/socratic/).

## Installation

### Using `skills` CLI

```sh
npx skills@latest add RossRichardson/skills
```

### Using Gemini CLI

```sh
gemini skills install https://github.com/RossRichardson/skills.git --path skills/socratic
```

### Manual clone / symlink

Clone the repository and symlink any skill directory into your agent's discovery root (for example, `~/.agents/skills`):

```sh
git clone https://github.com/RossRichardson/skills.git
ln -s "$PWD/skills/skills/socratic" ~/.agents/skills/socratic
```

## Validation

Run the unit tests for bundled skill scripts:

```sh
python3 -m unittest discover -s skills/socratic/scripts -p 'test_*.py'
```

## License

MIT — see [LICENSE](LICENSE).
