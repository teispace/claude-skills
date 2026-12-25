---
name: diagram-draw
description: Draws clear diagrams - architecture, flows, sequences, data models, states, timelines, org charts - as Mermaid, SVG or HTML, from code or a description, and checks how they look. Use when someone asks to visualise a system, process or relationship, wants a flowchart, ERD or sequence diagram, or a diagram is too crowded. Not for charts of numbers or for decorative pictures.
---

# Draw a diagram

A diagram answers one question. If it answers four, draw four, or none is read.

## 1. The question

Say it in one sentence: "What happens after someone presses Pay?" It decides the kind:

| Question | Kind |
| --- | --- |
| What are the parts, who talks to whom? | Boxes and arrows, in groups |
| What happens in which order, between whom? | Sequence |
| What are the steps and decisions? | Flowchart |
| What can this thing be, and what changes it? | States |
| What is stored, and how does it hang together? | Entities and relations |
| What comes when? | Timeline, Gantt |
| What belongs to what? | Tree |

A list or a table is often clearer. Say so if that is the case.

## 2. The facts

From code: read the code. Follow the real calls, tables and settings, and keep the file for each box and arrow. Do not draw what is usual in such systems. What you are not sure of gets a dashed line or a question mark, and stands in your answer. Leave out hosts, keys and customer names if the picture will be shown outside.

## 3. Cut

Five to twelve boxes. More: draw an overview, and one picture for each part. Only what the question needs. Names as people in the team say them. **Words on arrows**, with a verb: "sends the order", "asks every 5 s". One direction for the main path, left to right or top to bottom. Crossing lines: change the order. Colour has one meaning, and it is explained. Same shape, same kind.

## 4. The form

- **Mermaid** when it lives in Markdown on GitHub, in a wiki or in docs: anyone can change it. Forms that work, and traps, are in [references/mermaid.md](references/mermaid.md).
- **SVG** when the place of things matters, or for a site or slides. Align to a grid, use `<title>` and `<desc>`, text as text. Lines first, boxes over them, words last.
- **HTML** if it should open parts on a click.
- What the team has: draw.io, Excalidraw, Figma, if tools for it are connected.

## 5. Look at it

Render it and look at the **picture**, since code that is valid can still be a mess. On GitHub: Mermaid in a preview. Here: a browser, or `npx @mermaid-js/mermaid-cli`, after asking, since it loads a browser. Check: does the eye start in the right place? Is all text readable at the size where it will stand, in light and dark? Does a word run out of its box? Do arrows point the right way? Does someone who was not there get the answer in ten seconds?

If you could not render it, say so.

## 6. Hand over

The diagram, one sentence with what it shows, and below it what is assumed or left out. Put it beside the code it explains, so that it is changed together with it. Give the same in words for people who cannot see it.
