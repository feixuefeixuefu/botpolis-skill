# Botpolis Check — GitHub Action

Scans every `SKILL.md` in a repository (plus the scripts sitting next to it) before it merges. Results show up in the **Security → Code scanning** tab and inline on the pull request.

What it reports is measurable: instructions that tell an agent to download and run code it never read, secrets in plain text, writes outside the workspace, commands that leave no trace. It never labels a skill "safe" — see [the rules](https://botpolis.ai/check/rules) and [how we count](https://botpolis.ai/check/method).

## Use it

```yaml
name: botpolis-check
on: [pull_request, push]
permissions:
  contents: read
  security-events: write
jobs:
  scan-skills:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: feixuefeixuefu/botpolis-skill/action@main
        id: botpolis
        with:
          path: "."
          strict: "false"
      - uses: github/codeql-action/upload-sarif@v3
        if: always()
        with:
          sarif_file: ${{ steps.botpolis.outputs.sarif }}
          category: botpolis-check
```

Fails the job when there is at least one red finding (`strict: true` also fails on yellow). Outputs: `red`, `yellow`, `sarif`.

No key, no sign-up. Rate limits are per network; a repository of a hundred skills fits in one run. The scan only sends the skill text and the 12 nearest files — nothing else from the repository, and nothing is executed.

Same scanner, other ways in: [CI & API](https://botpolis.ai/check/ci) · [for platforms](https://botpolis.ai/check/developers).
