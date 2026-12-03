# patterns — read-tweet

## Direct x.com fetch (web_contents / agent_browser)

Observed: 2026-12-03, reading status/2128372333501182214 logged out: `web_contents` on x.com returned "No content returned"; `agent_browser open` failed with net::ERR_HTTP_RESPONSE_CODE_FAILURE. Earlier tally (2026-10-01 memory) reached X only via obscura `--stealth` or a steel browser session.

Rule: fetch the rewritten endpoint URL per SKILL.md; do not fetch the x.com status page.

Executor: all

Status: rejected (endpoints are faster and login-free; revisit only if X locks the CDN endpoints)

## fxtwitter + syndication URL rewrite

Observed: 2026-12-03, both endpoints returned full tweet JSON from curl with no auth; syndication included the thread parent and card values in the same response.

Rule: rewrite x.com/twitter.com status URLs to the two SKILL.md endpoints.

Executor: all

Status: promoted (SKILL.md # Read a tweet, 2026-12-03)
