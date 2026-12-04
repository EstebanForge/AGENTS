---
name: read-tweet
description: "Read tweets from x.com/twitter.com without login. Use for any tweet URL task: fetch one tweet, read a thread with parent context, or get tweet stats. Rewrite the status URL to api.fxtwitter.com (single tweet) or cdn.syndication.twimg.com (tweet plus parent)."
---

# Read a tweet

Rewrite the x.com/twitter.com status URL (`x.com/<user>/status/<id>`) to one of two public JSON endpoints. No auth, no login wall, curl-friendly.

## Single tweet: api.fxtwitter.com

`https://api.fxtwitter.com/<user>/status/<id>`

Returns `tweet.text`, author, likes/retweets/views/bookmarks, and `replying_to` + `replying_to_status` ids. Single tweet only: walk `replying_to_status` to climb a thread one call at a time.

## Tweet plus parent: cdn.syndication.twimg.com

`https://cdn.syndication.twimg.com/tweet-result?id=<id>&lang=en`

One call returns the tweet, its `parent` object (full text), and card `binding_values` (title/description of a linked article). Parent only, not the whole chain; repeat per reply id for deeper threads.

## Method

Fetch the rewritten URL with curl (bash) or `web_contents`. Verified live 2026-12-03 from a logged-out connection. If both endpoints fail (4xx/blocked), report the failure; do not fall back to fetching x.com directly (see `patterns.md`).
