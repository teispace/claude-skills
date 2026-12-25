---
name: data-report
description: Examines tables such as CSV, TSV or spreadsheet exports, finds errors in them, answers questions with correct calculations and writes a short report with fitting charts. Use when someone shares a data file and asks what is in it, for trends, totals, comparisons, a dashboard or a report, or to clean it up. Not for social media statistics or for building a database.
---

# From a table to an answer

Most wrong reports come from wrong data or a wrong question, and few from wrong sums. So: look, ask, count, check, write.

## 1. Look

```bash
python3 "${CLAUDE_SKILL_DIR}/scripts/table.py" sales.csv
python3 "${CLAUDE_SKILL_DIR}/scripts/table.py" sales.csv --by region --sum amount
```

It shows for each column the kind, gaps, different values, range, middle and odd entries, and finds double rows. It reads the file and changes nothing. For Excel files, export the sheet as CSV, or read it with a library that is already there.

Then find out: what is one row? One order, one line of an order, one day? What do the columns mean, in which unit, currency and time zone? What is left out? Guess from the data, write your guess down, and have it confirmed if the answer depends on it.

## 2. Ask

What will be decided with this? Turn the wish into a question that a number can answer. "How are sales going?" becomes "Are sales per open day higher this quarter than in the same one last year?"

## 3. Clean

Never change the original. Work on a copy, with a script that can run again, and write down each step with the number of rows it touched: "14 double rows removed", "3 dates in the future set aside". Do not fill gaps silently, and do not throw out odd values because they are odd. Common traps are in [references/traps.md](references/traps.md).

## 4. Count

- Calculate with code, never in your head. Keep the script.
- Give the number of rows behind each result.
- Middle and spread besides the mean, if the values are uneven, as money and time nearly always are.
- Compare like with like: same season, same length, same group. Mark a period that has not ended.
- Rates need a base: 3 of 4 is not "75% of customers".

## 5. Check

Do the parts add up to the whole? Does the total agree with one that the person knows? Take one row and follow it by hand. Calculate the main result in a second way. If it surprises you, assume a mistake first.

## 6. Write

1. The answer, in a sentence with its number.
2. Two to four findings, each with a number and what it means for the decision.
3. A chart where it shows something words cannot.
4. What the data cannot say, and the assumptions you made.
5. Where the script and the cleaned file are.

Charts: a line for time, bars for comparison, points for two measures. Bars start at zero. Title says the finding, axes have units, no 3D, no second axis, colours that also differ in brightness. For parts of a whole, bars are easier to read than a pie.

Say "went with", not "led to", unless there was an experiment. Personal data: use only the columns you need, no names in the report, and nothing goes to an outside service without a yes.
