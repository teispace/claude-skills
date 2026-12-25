---
name: plan-change
description: Turns a wish for a feature or larger code change into an agreed plan - questions, options, a design and small steps that can each be checked - before any code is written. Use when someone wants to build or redesign something that touches several files, is unsure about an approach, or asks for a plan, design doc or task breakdown. Not for small, clear edits.
---

# Plan a change

A plan is good when someone who does not know the conversation could build the right thing with it. It is too long when it repeats what the code will say.

## 1. Look before you ask

Read the code that the change touches, its tests, the project's rules and the last commits there. Find how the project already does similar things. Half of all questions answer themselves here, and the other half become sharper.

## 2. Ask what only the person knows

Why now? Who uses it? What must not break? What is "done", in one check that a person can do? What is out? Ask the questions together, each with your suggested answer, so that "yes to all" is possible. If the person wants to go on without answers, write your assumptions down and go on.

## 3. Offer a real choice

Two or three ways that differ in the main decision, not in details. For each: how it works in three sentences, what it costs, what it makes hard later. Say which you take and why. Always consider the smallest: use what exists, change the setting, do not build it. If there is only one sensible way, say so and do not invent others.

## 4. Write the plan

Keep it where the project keeps plans, else show it in the chat. One page if possible:

- **Goal**, and what is not part of it.
- **How it works**: the pieces, what goes between them, what is stored.
- **What can go wrong**: empty, twice, at the same time, no permission, half finished, large, old data.
- **Decisions**, each with its reason.
- **Steps.**
- **How we know it works.**

A step is one change that leaves everything running, with files, what changes, and the check with its expected result. The first step goes thinly through the whole path, so that wrong assumptions show on day one. Risky steps come early. Moving code and changing behaviour are separate steps.

If data or a public interface changes: add the new, move over, remove the old, each released alone, and a way back at each point.

## 5. Test the plan

Read it as someone who wants it to fail. Does every requirement have a step? Is there a word such as "handle", "properly", "etc." behind which work hides? Does each file and function named in it exist? Look.

Then show it and wait for a yes. While building, change the plan when reality differs, and say so. A plan that is followed against the facts is worse than none.
