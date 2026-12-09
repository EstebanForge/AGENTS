---
name: herdr-pane-browser
description: "Show a live web page in a Herdr pane beside the caller and drive it while the person clicks in the same pane. Use when the person wants to see or operate a page in their Herdr window: a local HTML file, a URL, an HTML plan, diagram, or mockup, or a browser surface both of you control."
---

## Scope

Needs a herdr-core terminal: `HC_TERMINAL_ID` must be set (every `hc` terminal carries it; plain ssh and tmux sessions do not) and the herdr-limon checkout must exist. When the person does not need to see or touch the page, use `agent-browser` instead; for one static image, render headless Chromium to a PNG and read it.

## Show a page

```bash
~/Dev/EstebanForge/herdr-limon/scripts/show.sh page.html            # local file
~/Dev/EstebanForge/herdr-limon/scripts/show.sh https://example.com page-2
```

Done when `terminal-browser ls --all` lists the browser under the page's title. The pane opens in the caller's space and tab, wherever the person is looking, and a second run replaces the previous pane.

## Drive the open page

Take the browser key from `terminal-browser ls --all` (the done check above), then:

```bash
terminal-browser action --browser <key> -- snapshot        # refs like @e3
terminal-browser action --browser <key> -- click @e3
terminal-browser action --browser <key> -- fill @e3 "text"
terminal-browser action --browser <key> -- eval "document.title"
```

The person's clicks and keys land on the same page while you drive it; confirm effects by reading the DOM with `eval`.

## The graphics-only pane

Pixels flow to the person over kitty graphics; text does not flow back, so `hc read` on the pane prints nothing. Verify state with `terminal-browser ls --all` or a screenshot from the person. The one-way relay is also why stock terminal-browser refuses herdr-core panes (their emulator never answers the graphics negotiation query), which is why `show.sh` launches with `PIXEL_SKIP_GRAPHICS_CHECK=1`, `env -u TERM_PROGRAM`, and `xvfb-run`; none of the three is removable (the ghostty identity misroutes the adapter, and Electron wants a display on this headless host). A leftover `herdr-files` worker serving local files on port 8734 is harmless; `hc kill herdr-files` frees it.
