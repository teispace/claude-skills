# Traps in tables

| Trap | How it shows | What to do |
| --- | --- | --- |
| Double rows | More rows than orders | Find what makes a row unique before you remove anything |
| Joined tables multiply | The total is larger after a join | Compare row counts and sums before and after each join |
| Numbers as text | `1.234,50`, `€ 12`, `1 200` | Find out the country's way of writing before converting |
| Dates | `03/04/26` | Look for a day above 12. If there is none, ask |
| Time zones | A peak at midnight, two days cut in half | Convert once, at the start, and write down the zone |
| Leading zeros lost | Postcodes with four digits | Read such columns as text |
| Large ids broken | Endings of `0000`, `1.2E+15` | The export went through a spreadsheet; get a new one |
| Codes for "nothing" | `-1`, `999`, `1900-01-01`, `N/A` | Treat as a gap, and count them |
| Total rows within the data | One value as large as all others together | Leave them out |
| Unended period | The last month drops | Leave it out or mark it |
| Change of method | A jump on one day in all groups | Ask what was changed that day |
| Only survivors | Only present customers in the table | Say so. It cannot explain why people left |
| Groups that turn the result | The total says one thing, each group the opposite | Show the groups |
| Many comparisons | "Works on Thursdays in Zone 4" | With twenty looks one is a chance hit. Say how many you made |
| Percent and percent points | From 4% to 6% | "Two points", or "half as much again" |

## Formulas in CSV

A cell that begins with `=`, `+`, `-` or `@` can run as a formula when the file is opened in a spreadsheet. If your output holds text by strangers, put a `'` in front of such cells.
