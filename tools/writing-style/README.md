# Writing style

Installs the `writing-style` skill for Codex or Hermes Agent. The installer also accepts the old name, `personal-writing-style`, and removes the old copy.

This skill captures one author's writing voice across manuscripts, reports, emails, documentation, and agent responses. Its core works on its own and pairs with two stdlib-only deterministic check scripts (`scripts/prose_lint.py` and `scripts/source_diff.py`). Additional references provide scientific-writing guidance, correction-based voice evidence, a comment ledger of rules with evidence strength and before and after pairs, an anti-slop audit, rules for guides and UI text, a collaborative review workflow, and a split-axis independent-critic loop with a 1:1 capped author-comment emulation mode. All examples in the references are invented and make the same point as the private originals.

The repository's `humanizer` remains available as a separate generic skill. When both are active, the explicit preferences in `writing-style` take priority.

## Install

Windows:

```powershell
& ([scriptblock]::Create((irm https://raw.githubusercontent.com/Fr4nzz/AI_Assistant_Tools/main/scripts/install.ps1))) -Tool writing-style
```

Linux:

```bash
bash <(curl -fsSL https://raw.githubusercontent.com/Fr4nzz/AI_Assistant_Tools/main/scripts/install-linux.sh) writing-style
```

Restart Codex Desktop or reload the Hermes session after installation.

Other agents that read `~/.agents/skills` (for example Antigravity) can use the same files: copy the `skill/` folder to `~/.agents/skills/writing-style/`.

## Test

Start a new chat and ask:

```text
Use the writing-style skill to revise this text while preserving its meaning:
[paste text]
```
