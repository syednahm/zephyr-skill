# zephyr-skill

A skill for coding agents that write [Zephyr](https://zephyrproject.org) firmware. It works with any agent that reads
[Agent Skills](https://agentskills.io/specification), such as Claude Code, Codex, Cursor and Grok Build. It has three parts:

- `scripts/zsim` runs an app or a test suite on this computer without a board, with an MQTT broker beside it if needed. People can use it without an agent.
- [references/corrections.md](references/corrections.md) lists what is wrong or out of date in the guides below, checked against Zephyr 4.5.
- [SKILL.md](SKILL.md) points an agent to the right guide in [zephyr-agent-skills](https://github.com/beriberikix/zephyr-agent-skills), a separate project
  by beriberikix under Apache 2.0. The guides are not copied here.

## Install

```sh
git clone https://github.com/syednahm/zephyr-skill.git ~/Developer/zephyr-skill
git clone https://github.com/beriberikix/zephyr-agent-skills.git ~/Developer/zephyr-agent-skills
git -C ~/Developer/zephyr-agent-skills checkout ed63cdf      # the version the corrections were checked against
mkdir -p ~/.agents/skills ~/.claude/skills
ln -s ~/Developer/zephyr-skill ~/.agents/skills/zephyr
ln -s ~/Developer/zephyr-skill ~/.claude/skills/zephyr       # for Claude Code
```

`zsim` needs Docker and a Zephyr workspace. `--arm` also needs `west` and the Zephyr SDK on the computer. Tested on an Apple silicon Mac with Zephyr 4.5.0-rc3.

## Change it

Run `tests/run.py` after changing `zsim`. Facts about one project belong in that project, not here.
