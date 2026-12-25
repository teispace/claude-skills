---
name: debug-cause
description: Finds the cause of a bug, crash, failing test, wrong result, slowdown or broken build with evidence before changing code. Use when something fails, behaves differently here than elsewhere, broke after an update, happens only sometimes, or when earlier fixes did not help. Not for writing new features or for general code review.
---

# Find the cause

The rule: no fix before you can say what causes the fault, and show it. Guessing feels fast, and leaves the fault in place under a patch.

## 1. See it

- Read the whole message, and the whole trace. The first error counts; later ones often follow from it.
- Make it happen on demand, with the smallest input. Write down the exact command and result. If it happens only sometimes, count: 3 of 50.
- Cannot make it happen? Collect more: logs, versions, data, time, who sees it. Do not fix something you cannot see; add what will show it next time.

## 2. Close in

- **What changed?** Commits, packages, settings, data, certificates, the clock. `git bisect` finds the commit when there is a check that can run by itself.
- **Where does right turn into wrong?** Follow the bad value backwards from where it shows. At each border between parts print what goes in and what comes out. Cut the way in half each time.
- **What works?** Compare with a similar place that does. List every difference, including those that "cannot matter".
- **Is it what you think it is?** Is this file the one that runs? The right version, branch, server, cache? Put in something that must fail, and see it fail.

## 3. Say it, then test it

One sentence: "X happens because Y; so if I do Z, I will see W." Change one thing and look. Wrong? Undo it before the next idea, and write down what you now know. Keep the list; it stops you from walking in circles.

**After three wrong ideas, stop.** Something you take for granted is false. Go back to the facts, question the design, or show the person what you know, what you ruled out and what you would need.

## 4. Fix the cause

- A test that fails because of this fault, then the smallest change at the place where it arises, not where it shows.
- A wait, a retry, a `try` around it, or a check for null is a fix only if you can say why the case is legitimate.
- Look for the same mistake elsewhere.
- Run the first command from step 1 again, then the tests around it.
- Take out your print lines and trial changes.

## 5. Tell

What the cause was, how you know, what you changed, where else it could strike, and what you could not check. If it is likely and not proved, use the word "likely".

## Slow things

Measure before you change anything, with real sizes. Find the one place where the time goes. Change it, measure again in the same way, and give both numbers. Take back what did not help.

## Broken in production

First stop the harm: go back to the last version, turn the feature off. Keep logs and state before they are gone. Then find the cause. Anything that changes production needs a person's yes.
