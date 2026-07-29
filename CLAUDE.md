# Claude instructions

Read and follow [AGENTS.md](AGENTS.md). Treat `workflows/` as orchestrators and
`capabilities/` as directly invocable operations. During installation, resolve
`dependencies.txt` and copy each selected leaf skill into Claude's flat skills
runtime. When a selected capability contains `agent/*/AGENT.md`, materialize
that read-only contract with Claude's native specialized-agent format when
supported; the capability must still work without it.
