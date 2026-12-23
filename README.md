# Codex Arena

Ask Codex for independent proposals, compare them in a seeded tournament, then combine compatible ideas and audit the result.

```text
$arena --agents 8 Design a recovery plan for interrupted imports.
Use local sources only. Include failure cases and acceptance tests.
```

## Install

Ask Codex to install `skills/arena` from [KITH-web-studio/codex-arena](https://github.com/KITH-web-studio/codex-arena/tree/main/skills/arena) with `$skill-installer`. Or copy the entire `skills/arena` directory into your Codex skills directory, normally `~/.codex/skills/arena`. Start a new chat if discovery needs refreshing.

Requires Python 3.9+ and a Codex client with subagents. Python uses the standard library. Codex performs the model work and consumes your normal usage allowance.

## Choose a size

| Request | Competitors | Bracket jobs | Synthesis + audit |
| --- | ---: | ---: | ---: |
| `--quick` | 4 | 19 | 2 |
| Default | 8 | 43 | 2 |
| `--agents 16` | 16 | 91 | 2 |
| `--agents 32` | 32 | 187 | 2 |
| `--agents 100` | 100 | 595 | 2 |

Use `--seed 7` to reproduce the strategy cards and initial pairings. Model answers can vary. `--wave 3` limits workers per wave subject to available slots. An optional baseline comparison costs one extra job. Repairs may require another review.

For limited concurrency, the coordinator can run `bracket.py prompts attack --batch-size 6 --dir "<run>"` during the attack phase. A fresh worker handles each list of briefs. Each list covers one role across distinct matches. This reduces model calls at the cost of sharing context between different matches. Independent initial proposals, synthesis and audit stay separate.

## How a run works

1. Each competitor gets the same task and a distinct combination of reasoning mode, workflow and strategy. The cards leave the solution open.
2. In each pair, both sides challenge the other and revise their own answers. A separate judge sees the submissions without their cards. The [rubric](skills/arena/rubric.md) defines scoring, fatal flaws and tie breaks.
3. A new reviewer considers every original and last proposal. The reviewer records what to adopt, adapt, reject or count as a duplicate in `ideas.json`, then writes `synthesis.md`.
4. A fresh auditor checks the combined design. Changing the task, synthesis or idea ledger invalidates the previous audit. The coordinator addresses the findings and states remaining limitations.

Agreement between agents does not prove correctness. Validate consequential claims against primary sources and real tests.

## Inspect or resume

Use an empty private run directory outside the project. Briefs and answers can contain sensitive data. Never commit them. Only the coordinator writes tournament state. Use only run directories you trust.

```sh
python -X utf8 skills/arena/bracket.py plan --agents 16 --wave 3
python -X utf8 skills/arena/bracket.py status --dir "<run>"
python -X utf8 skills/arena/bracket.py next --dir "<run>"
python -X utf8 skills/arena/finish.py next --dir "<run>"
```

The helpers track progress and generate briefs. Codex launches the workers. See [SKILL.md](skills/arena/SKILL.md) for the full workflow. After the bracket, `finish.py next` prepares the synthesis, then the audit, then points to the audit for review.

## Development

Run `python -X utf8 -m unittest discover -s tests -v` from the root. Tests use temporary fixtures and simulated verdicts. They make no model calls.

## Attribution

Adapted from [Jake Schincariol's Arena](https://github.com/Jakeschincariol/arena-skill/tree/df07b8e518e10cdecd8cd7712d9958b6f396250e). The original bracket engine, cards, templates, rubric and tests are distributed under the [MIT license](LICENSE). This adaptation adds Codex orchestration, smaller defaults, validation, cross-proposal synthesis and independent review.
