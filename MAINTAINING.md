# Running the ideas board

Notes for Robin. The board is public: never post anything about a customer (name, email, key, invoice, plan, or that someone is a customer at all). Customer suggestions that arrive by email go on the board only in your own words, with nothing that points back to them.

## Every week (10 minutes)

- Answer new ideas within a few days, even with "Thanks, noted".
- Merge duplicates: comment "Votes are on #N", lock it, close it as a duplicate.
- Give each new idea its Sidekick label. Add a status (`planned`, `in progress`, `not now`) once you've decided, with one sentence on why.
- Glance at the top ideas (Ideas → Sort by Top). They're a guide, not an order.

## When something ships (closing the loop)

1. Comment on the idea: what changed, how to use it, a link. Everyone who commented or pressed Subscribe gets a GitHub notification. Upvoting alone doesn't notify anyone, so this comment and the newsletter both matter.
2. Swap the status to `shipped` and close the discussion.
3. Add it to `CHANGELOG.md` in `ios-a11y-mcp`, then to the next newsletter on Buttondown: "You voted for it, it's here", with the vote count and a link to the idea.
4. Post the same short video or image on your accounts (Antoine reuses one visual everywhere so people recognise it).

## When a coming-soon Sidekick ships

Do the steps above on its idea, and make sure its page on zerotoaccessible.com no longer says "coming soon".

## Setting it up again

`python3 seed/setup.py --dry-run` shows what would change; without `--dry-run` it creates the repo, labels and starter posts, skipping what exists.
