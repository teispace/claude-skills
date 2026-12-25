---
name: social-measure
description: Reads social media numbers from exports or connected accounts and says which posts worked, how sure that is and what to try next. Use when someone asks how their posts are doing, wants a social report, compares formats or posting times, or shares analytics from Instagram, TikTok, YouTube, LinkedIn or X. Not for website analytics.
---

# Read the numbers

The question is always: what do we do differently next week? A table without an answer to that is not a report.

## Get them

- **Posts sent with `social-publish`**: `python3 "${CLAUDE_SKILL_DIR}/../social-publish/scripts/social.py" measure` adds a row for each post to `social/numbers.csv`. Run it daily to see how a post grows. X charges for each post read.
- **Exports**: each network's own statistics page has one. They hold more: reach, watch time, saves, clicks.
- **A screenshot**: copy the figures into a table and have the person check it.

Look at the raw file first: date range, time zone, empty fields, posts counted twice, paid reach mixed with unpaid. Say what is missing. A missing number is not zero.

## Compare fairly

1. **Same network only.** A view means something different on each.
2. **Same age.** Compare posts after the same number of days, for example seven.
3. **Rates, and say of what.** Shares per 1,000 views. "Engagement rate" has several formulas; write down yours.
4. **The middle, not the mean.** One post that ran away spoils a mean. Give the median, and name the outlier.
5. **Count before you conclude.** With three posts of a kind there is no pattern, there is a hint. Below about ten of each, write "maybe".
6. **Same time does not mean cause.** The Tuesday posts may have done better because the good films came out on Tuesdays.

## What the numbers can say

| Number | Says something about |
| --- | --- |
| Views or reach | The first line or first seconds, and luck |
| Watch time, share watched to the end | Whether it kept its promise |
| Shares, saves | Whether it was useful or said something for them |
| Comments | Whether there was something to say. Read them: anger counts too |
| Clicks, sign-ups, sales | The goal. If it was never measured, say that first |
| Followers | Slow, and easily bought. Never the main number |

## The report

Half a page:

1. **The answer** in two sentences.
2. **What worked and what did not**, with the posts linked, the numbers, and how sure you are: clear, likely, maybe.
3. **What we do next**: at most three changes, each with how we will see whether it helped.
4. **What we do not know**, and what it would take.

Add one chart only if it shows something the sentence does not. Do not compare with "industry averages" unless you can link the source and it measures the same thing. Do not praise. If the posts did nothing for the goal, write that.

Then change the plan: `social-plan`.
