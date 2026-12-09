---
name: herdr-pane-browser
description: Show a live web page in a Herdr pane next to the caller with herdr-limon's scripts/show.sh and drive it with terminal-browser action while the person clicks in it. Use when the person asks to see, open, or check a page or HTML in their Herdr window, wants a browser surface both of you can operate, or wants an HTML plan, diagram, or mockup presented visually.
---

## Scope

Runs only from a herdr-core terminal: `HC_TERMINAL_ID` must be set (it is in every `hc` terminal; plain ssh and tmux sessions have none) and the herdr-limon checkout must exist. When the person does not need to see or touch the page, use `agent-browser` instead. For one static image, render headless Chromium to a PNG and read it.

## Show a page

```bash
~/Dev/EstebanForge/herdr-limon/scripts/show.sh page.html            # local file
~/Dev/EstebanForge/herdr-limon/scripts/show.sh https://example.com page-2
```

Done when `terminal-browser ls --all` lists the browser with the page's title. Local files are served on loopback port 8734 by a hidden `herdr-files` worker; a URL is opened as-is. The pane opens in the caller's space and tab, and a second run replaces the previous pane.

## Drive the open page

```bash
terminal-browser ls --all                                  # note the browser key
terminal-browser action --browser <key> -- snapshot        # refs like @e3
terminal-browser action --browser <key> -- click @e3
terminal-browser action --browser <key> -- fill @e3 "text"
terminal-browser action --browser <key> -- eval "document.title"
```

The person's clicks and keys land on the same page while you drive it. Confirm effects by reading the DOM with `eval`, not by assuming a snapshot landed.

## Gotchas the environment does not confess

- `hc read` on the pane prints nothing: the pane holds kitty graphics, not text. An empty read is not a dead pane; check `terminal-browser ls --all` or ask the person for a screenshot.
- herdr-core panes relay kitty graphics but never answer the negotiation query, which is why stock terminal-browser refuses them. `show.sh` launches with `PIXEL_SKIP_GRAPHICS_CHECK=1`, `env -u TERM_PROGRAM`, and `xvfb-run`; none of the three is removable (the ghostty identity misroutes the adapter, and Electron wants a display on this headless host).
- A leftover `herdr-files` worker on port 8734 is harmless; `hc kill herdr-files` frees it.
