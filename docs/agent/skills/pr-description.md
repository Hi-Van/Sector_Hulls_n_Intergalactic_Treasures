# PR description

A PR description is for two readers: an unfamiliar engineer reading the branch for the first time, and a future maintainer who returns later to modify it. It has three sections in this order: Summary, Changes, Testing. The summary tells the story of the change. The table maps every changed file to its role in that story. Testing shows the evidence.

**Writing goal:** after a 30-second skim of Summary, an unfamiliar engineer understands why the branch exists and what changed. Months later, a maintainer can use the same description to find the files that own the behavior and know what to preserve when changing it. The table is the lookup index, not a second telling.

**Audience and conciseness:** give both readers the intent, the behavior, the main moving parts, and any invariant, boundary, or rollback path a modifier could break. Leave out transient reviewer details and diff restatements. Keep the description moderately concise: two to four short paragraphs for Summary, one row per changed file, and compact Testing bullets. Cut filler and repetition, not context a future maintainer needs.

**Final edit pass.** Apply the cleanup twice to the finished description: once to tailor it for unfamiliar engineers and future maintainers, and once to refine wording for moderate conciseness while keeping every fact and test result exact. Use the local `unslop` guide (`docs/agent/skills/unslop.md`) for both passes. Do both passes by hand if the guide cannot be read: remove em dashes, filler phrases, chatbot phrasing, bold spam, and abstract vocabulary; prefer plain words and active voice; and keep every sentence concrete and exact.

## Output contract

Return exactly these three headings, in this order.

````markdown
## Summary

## Changes

| File | Change | Purpose |
| --- | --- | --- |
| `path/to/file` | Added | What the file does in the summary's story. |

## Testing
````

**Summary.** Write two to four short paragraphs of narrative prose, with no bullets, no file paths, and no commit list. Tell the story: what problem or need existed before the branch, what the branch introduces, how the main pieces work together, what a user or reviewer should now expect, and what a future maintainer must preserve or can change safely. Write for an engineer who has not read the branch or its spec, then check that someone returning months later would know where the behavior lives and which invariant matters. Leave line-level mechanics and per-file detail to the other sections.

**Changes.** Run `git diff --name-status <base>...HEAD` and include every listed path, including tests, docs, config, and binary assets. Give each changed file one row. Use `Change` values such as `Added`, `Modified`, `Deleted`, or `Renamed`. In `Purpose`, state what the file does for the change in the summary's vocabulary: its job in the story, not a restatement of the diff and not "updated docs". When several files share a purpose, for example several diagrams, still name every path and give each one its role.

**Testing.** List the proof: every command actually run with its observed result, metrics, and any manual check. Name the unit or contract tests created in this branch. Add screenshots or links to visual artifacts when the change has a visual result, such as a UI or generated diagram. For a CLI, library, or backend change with no visual output, state that no UI screenshots apply and point to any sample output or diagrams. Never invent commands, counts, or screenshots.

## Example

```markdown
## Summary

Customers can now pause a subscription from the billing page instead of contacting support. Pausing keeps the account and data intact, stops the next renewal, and resumes on the date the customer picks. The billing service records the pause window, and the renewal job skips paused accounts.

## Changes

| File | Change | Purpose |
| --- | --- | --- |
| `src/billing/pause.ts` | Added | Stores the pause window and enforces resume dates. |
| `src/jobs/renew.ts` | Modified | Skips paused subscriptions during renewal. |
| `src/routes/billing.ts` | Modified | Adds the pause and resume endpoints. |
| `tests/pause.test.ts` | Added | Covers pause windows, resume dates, and renewal skip. |
| `docs/billing.md` | Modified | Documents the pause window and its customer-visible effects. |

## Testing

- `npm test`: 88 passed, 0 failed.
- Manual: paused a subscription, confirmed the renewal job skipped it, then resumed it.
- Screenshot: `docs/images/pause-control.png` shows the Pause button beside Cancel on the billing page.
```

## Checks before returning

- Summary reads as narrative prose about behavior and intent, with no file paths or commit list.
- An unfamiliar engineer can follow the change, and a future maintainer can see the behavior, moving parts, and invariants to preserve when modifying it.
- The description is moderately concise: no filler, no restated diff, and no cut detail a maintainer needs.
- The final text has passed the cleanup pass for audience fit and moderate conciseness using the local `unslop` guide, or the self-contained rules if the guide could not be read.
- The table has one row for every path from `git diff --name-status`, and each Purpose cell ties the file to the summary's story.
- Testing names tests created or run, shows commands and observed results, and places screenshots or "no UI screenshots apply" in Testing.
- Exactly the three headings `## Summary`, `## Changes`, and `## Testing` appear, in that order.
