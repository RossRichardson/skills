# Agent Skills

Reusable agent skills organized under `skills/`, each in its own self-contained directory.

## Skills

| Skill | Description |
| --- | --- |
| [`review-by-questioning`](skills/review-by-questioning/SKILL.md) | Review PR claims through one to three focused plain-language questions, verify the answers against evidence, and uncover implementation gaps. Includes question families, calibration cases, an evaluation protocol, and an offline ranking helper. |
| [`audit-state-machines`](skills/audit-state-machines/SKILL.md) | Audit a codebase or subsystem to map its explicit and implicit state machines, prove reachable invalid states or transitions with minimal failing tests, and group confirmed bugs into prioritized draft issues. |

## Installation

### Using `skills` CLI

```sh
npx skills@latest add RossRichardson/skills
```

### Using Gemini CLI

```sh
gemini skills install https://github.com/RossRichardson/skills.git --path skills/review-by-questioning
```

### Manual clone / symlink

Clone the repository and symlink any skill directory into your agent's discovery root (for example, `~/.agents/skills`):

```sh
git clone https://github.com/RossRichardson/skills.git
ln -s "$PWD/skills/skills/review-by-questioning" ~/.agents/skills/review-by-questioning
```

## Validation

Run the unit tests for bundled skill scripts:

```sh
python3 -m unittest discover -s skills/review-by-questioning/scripts -p 'test_*.py'
```

## License

MIT — see [LICENSE](LICENSE).
