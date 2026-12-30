# Anime Director

@AGENTS.md

In Claude Code you start the specialists from `.claude/agents` yourself, because a specialist can't start another one. The full skill is [skills/anime-director/SKILL.md](skills/anime-director/SKILL.md). Read the pages it links to when you need them. If an agent is missing, use its text from `team/roles.json`.

Find out which film is meant from the conversation first, and ask only when it is still unclear. Check that you may read a film folder beside this one before you open it. If a tool can't see pictures or hear sound, say so.

`tools/codex_cli.py` runs any role through a signed-in Codex, and `tools/make_image.py` makes pictures. The same rules apply to both. Never send keys, or unreleased film material without the director's yes, and don't count one Codex answer as two reviews.
