# Pi Configuration Reference

> Reproduce this pi setup on a fresh machine. Prompts and skills are symlinked from this repo (`prompts/`, `skills/`) by `manage.sh sync`.

## Core settings (`~/.pi/agent/settings.json`)

- `defaultProvider: fireworks`, `defaultModel: accounts/fireworks/models/deepseek-v4p1-flash-1214`
- `defaultThinkingLevel: high`; `modelThinkingLevels` pins `zai/glm-5.3-flash` to `high`
- `compaction.enabled: true` with a per-model override for `fireworks/accounts/fireworks/models/deepseek-v4p1-flash-1214` (`reserveTokens: 209715`, `keepRecentTokens: 167772`); `observational-memory.compactAfterTokensRatio: 0.68`
- `retry.enabled: true`, `steeringMode: all`, `followUpMode: one-at-a-time`, `theme: dark`
- `defaultTools: ["+codemode"]`, `tuiMode: regular`, `transport: auto`, `treeFilterMode: default`
- `terminal`: `images: kitty`, `imageWidthCells: 80`, `showTerminalProgress: true`
- `tokenSpeed`: `display: full`, `useProviderTokens: false`, `countStrategy: direct`, `endTpsBehavior: average`
- `outputPad: 1`, `editorPaddingX: 2`
- `enabledModels` (11): `zai/glm-5.3-flash`, `antigravity/claude-sonnet-5-5`, `zai/glm-5.4`, `antigravity/gemini-4-neon`, `claude-bridge/claude-sonnet-5-5`, `claude-bridge/claude-opus-5-5`, `claude-bridge/claude-haiku-5-5`, `minimax/MiniMax-M4`, `antigravity/gemini-helium`, `fireworks/accounts/fireworks/models/glm-5p3-flash`, `fireworks/accounts/fireworks/models/deepseek-v4p1-flash-1214`

The `claude-bridge` and `antigravity` providers come from the `pi-claude-bridge` and `pi-antigravity-bridge` extensions; `zai` is hand-defined in `models.json` (next section); `fireworks` and `minimax` come from the built-in provider catalog.

## Custom models (`~/.pi/agent/models.json`)

Hand-defined providers on top of the built-in catalog. `deepseek.apiKey` is a real secret; not tracked in this repo.

| Provider | API | Models |
|---|---|---|
| `deepseek` | `openai-completions` (`api.deepseek.com`) | `deepseek-v4-pro`, `deepseek-v4-flash` — 1M context, 384k max output, reasoning |
| `zai` | `anthropic-messages` (`api.z.ai/api/anthropic`) | `glm-5.2`, `glm-5.3`, `glm-5.3-flash` — 1M context, 131k max output, reasoning; flash also takes image input |

Both deepseek models pin `thinkingFormat: deepseek` and map every thinking level below `xhigh` to `high`.

## Web Providers (`~/.pi/agent/web-providers.json`)

```json
{
  "tools": {
    "search": "exa",
    "contents": "exa",
    "research": "exa",
    "answer": "exa"
  },
  "providers": {
    "brave": {
      "credentials": { "search": "REDACTED" }
    },
    "exa": {
      "credentials": { "api": "REDACTED" }
    }
  }
}
```

> Secrets redacted. Set `brave.credentials.search` and `exa.credentials.api` to your own keys. Not tracked in this repo.

## MCP Servers

Pi has no native MCP support. MCP servers run through the `mcp-cli-ent` CLI instead; each machine keeps its config at `~/.config/mcp-cli-ent/mcp_servers.json`, provisioned from the canonical registry in this repo: [`../configs/mcp_servers.json`](../configs/mcp_servers.json). Docs, memory, and codegraph are covered by native pi extensions, so no MCP servers are wired into Pi itself.

Enabled servers:

- `agentmemory` — cross-session memory (native `pi-agentmemory` extension)
- `ai-vision` — image/video analysis (Gemini)
- `brave-search` — web search, images, news
- `codegraph` — local code knowledge graph
- `context7` — library docs and snippets
- `ghidra` — reverse engineering (GhidraMCP; needs Ghidra GUI + plugin on HTTP :8080)

Disabled but available: `chrome-devtools`, `playwright`, `sequential-thinking`, `deepwiki`, `time`, `cipher`.

## Extensions

Installed packages (all active, 35 total). Verified via `pi list`.

### Package sources and install commands

Each package was located in this order: 1. [pi.dev/packages](https://pi.dev/packages), 2. npm registry (keywords `pi-extension`, `pi-package`), 3. GitHub. First match wins. 33 of 35 are in the pi.dev catalog. 2 are GitHub-only.

| Package | Found on | Install command |
|---|---|---|
| `pi-web-providers` | pi.dev/packages | `pi install npm:pi-web-providers` |
| `pi-nested-agents-md` | GitHub | `pi install git:github.com/code-yeongyu/pi-nested-agents-md` |
| `@ff-labs/pi-fff` | pi.dev/packages | `pi install npm:@ff-labs/pi-fff` |
| `@upstash/context7-pi` | pi.dev/packages | `pi install npm:@upstash/context7-pi` |
| `@estebanforge/pi-agentmemory` | pi.dev/packages | `pi install npm:@estebanforge/pi-agentmemory` |
| `@juicesharp/rpiv-ask-user-question` | pi.dev/packages | `pi install npm:@juicesharp/rpiv-ask-user-question` |
| `pi-token-burden` | pi.dev/packages | `pi install npm:pi-token-burden` |
| `@estebanforge/pi-codegraph-enhanced` | pi.dev/packages | `pi install npm:@estebanforge/pi-codegraph-enhanced` |
| `@estebanforge/pi-ask-codex` | pi.dev/packages | `pi install npm:@estebanforge/pi-ask-codex` |
| `@estebanforge/pi-slack-me` | pi.dev/packages | `pi install npm:@estebanforge/pi-slack-me` |
| `@pi-kaush/pi-inline-skill-identifier` | pi.dev/packages | `pi install npm:@pi-kaush/pi-inline-skill-identifier` |
| `@estebanforge/pi-token-cost-ledger` | pi.dev/packages | `pi install npm:@estebanforge/pi-token-cost-ledger` |
| `pi-agent-browser-native` | pi.dev/packages | `pi install npm:pi-agent-browser-native` |
| `@pi-stef/atlassian` | pi.dev/packages | `pi install npm:@pi-stef/atlassian` |
| `@estebanforge/pi-git-me` | pi.dev/packages | `pi install npm:@estebanforge/pi-git-me` |
| `@estebanforge/pi-asana-me` | pi.dev/packages | `pi install npm:@estebanforge/pi-asana-me` |
| `@estebanforge/pi-ask-claude` | pi.dev/packages | `pi install npm:@estebanforge/pi-ask-claude` |
| `@estebanforge/pi-hostname` | pi.dev/packages | `pi install npm:@estebanforge/pi-hostname` |
| `@estebanforge/pi-zendesk-me` | pi.dev/packages | `pi install npm:@estebanforge/pi-zendesk-me` |
| `@estebanforge/pi-antigravity-bridge` | pi.dev/packages | `pi install npm:@estebanforge/pi-antigravity-bridge` |
| `pi-redact-all` | pi.dev/packages | `pi install npm:pi-redact-all` |
| `pi-observational-memory` | pi.dev/packages | `pi install npm:pi-observational-memory` |
| `umputun/revdiff` | GitHub | `pi install https://github.com/umputun/revdiff` |
| `@estebanforge/pi-rtk-optimizer` | pi.dev/packages | `pi install npm:@estebanforge/pi-rtk-optimizer` (maintained fork of the inactive MasuRii original) |
| `@estebanforge/pi-tool-display` | pi.dev/packages | `pi install npm:@estebanforge/pi-tool-display` (maintained fork of the inactive MasuRii original) |
| `@estebanforge/pi-image-inline` | pi.dev/packages | `pi install npm:@estebanforge/pi-image-inline` |
| `@tangentyh/pi-auto-rename` | pi.dev/packages | `pi install npm:@tangentyh/pi-auto-rename` |
| `pi-system-prompt-trim` | pi.dev/packages | `pi install npm:pi-system-prompt-trim` |
| `@estebanforge/pi-egm` | pi.dev/packages | `pi install npm:@estebanforge/pi-egm` |
| `@thoth-agents/pi-todo` | pi.dev/packages | `pi install npm:@thoth-agents/pi-todo` |
| `pi-better-render` | pi.dev/packages | `pi install npm:pi-better-render` |
| `pi-bg-bash` | pi.dev/packages | `pi install npm:pi-bg-bash` |
| `pi-claude-bridge` | pi.dev/packages | `pi install npm:pi-claude-bridge` |
| `pi-claude-artifacts` | pi.dev/packages | `pi install npm:pi-claude-artifacts` |
| `pi-quiet-tools` | pi.dev/packages | `pi install npm:pi-quiet-tools` |

Notes:

- `pi-nested-agents-md` is not in the pi.dev catalog and has no npm package under its bare or scoped name. GitHub is the only source; install with the `git:` form. `umputun/revdiff` is also outside the catalog and is installed here from the plain URL form, which clones the repo head the same way the `git:` form does.
- The pi.dev catalog indexes npm packages tagged `pi-extension` or `pi-package`. A catalog page per package lives at `https://pi.dev/packages/<name>`.

```json
"packages": [
  "npm:pi-web-providers",
  "git:github.com/code-yeongyu/pi-nested-agents-md",
  "npm:@ff-labs/pi-fff",
  "npm:@upstash/context7-pi",
  "npm:@estebanforge/pi-agentmemory",
  "npm:@juicesharp/rpiv-ask-user-question",
  "npm:pi-token-burden",
  "npm:@estebanforge/pi-codegraph-enhanced",
  "npm:@estebanforge/pi-ask-codex",
  "npm:@estebanforge/pi-slack-me",
  "npm:@pi-kaush/pi-inline-skill-identifier",
  "npm:@estebanforge/pi-token-cost-ledger",
  "npm:pi-agent-browser-native",
  "npm:@pi-stef/atlassian",
  "npm:@estebanforge/pi-git-me",
  "npm:@estebanforge/pi-asana-me",
  "npm:@estebanforge/pi-ask-claude",
  "npm:@estebanforge/pi-hostname",
  "npm:@estebanforge/pi-zendesk-me",
  "npm:@estebanforge/pi-antigravity-bridge",
  "npm:pi-redact-all",
  "npm:pi-observational-memory",
  "https://github.com/umputun/revdiff",
  "npm:@estebanforge/pi-rtk-optimizer",
  "npm:@estebanforge/pi-tool-display",
  "npm:@estebanforge/pi-image-inline",
  "npm:@tangentyh/pi-auto-rename",
  "npm:pi-system-prompt-trim",
  "npm:@estebanforge/pi-egm",
  "npm:@thoth-agents/pi-todo",
  "npm:pi-better-render",
  "npm:pi-bg-bash",
  "npm:pi-claude-bridge",
  "npm:pi-claude-artifacts",
  "npm:pi-quiet-tools"
]
```

### Local extensions (`~/.pi/agent/extensions/`)

- `atuin.ts` — records pi bash commands in Atuin history with author `pi`
- `pi-couch-artifacts.ts`, `pi-couch-bridge.ts` — symlinks into `~/Dev/EstebanForge/pi-couch/extensions/`
- `pi-rtk-optimizer/config.json` — rewrite mode, output compaction (8k truncate, aggregate tests/build/lint, group search), guard when rtk is missing
- `pi-tool-display/config.json` — tidy and hashline cards, tool overrides, hidden read/search/mcp output, opencode-style bash output
- `_mask-model-footer.ts.ext` — disabled (`.ext` suffix)

### Auxiliary config files (`~/.pi/agent/`)

- `pi-git-me.json`: `confirmWrite: true`, `allowHeadlessWrite: false`, `denyShellCommit: true`
- `ask-claude.json`: `defaultEffort: default`
- `ask-antigravity.json`: `defaultModel: flash`, `defaultThinking: medium`
- `pi-agentmemory.json`: `agentmemory-npx-fallback: false`
- `pi-vision-handoff.json`: `enabled: true`, `visionModel: antigravity/gemini-3-8-flash` (leftover config; package not installed)
> `@estebanforge/pi-token-cost-ledger` owns token-spend tracking end to end:
> a per-day JSONL ledger plus the `/token-usage` report (real USD and
> API-equivalent USD). It replaces the deprecated `@ctogg/pi-cost-counter`
> and the old host-side script stack.
> Full setup: [AGENT-PI-cost-tracking.md](AGENT-PI-cost-tracking.md).
