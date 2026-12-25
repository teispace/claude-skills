# Going live

Take what applies. A small site needs five lines of this.

## Before

- [ ] All checks passed on exactly this commit
- [ ] Settings and keys exist in the target, with their names checked, not their values shown
- [ ] Data change tried on a copy of real size, with its time measured
- [ ] Backup is there, and was once restored
- [ ] Old and new version can run side by side for a while
- [ ] The way back is written as commands, with the person who may use it
- [ ] Someone is there for the next hours. Not on Friday evening
- [ ] Those who answer customers know

## Data changes

Each line is a release of its own:

1. Add the new column or table, empty and optional.
2. Write to both, read from the old.
3. Fill in the old rows in small portions.
4. Read from the new. Compare.
5. Stop writing to the old.
6. Remove the old, weeks later.

Renaming and dropping in one release breaks the version that is still running. On large tables watch for locks: in PostgreSQL build indexes `CONCURRENTLY`, set `lock_timeout`.

## Out

| Way | When |
| --- | --- |
| All at once | Small, easy to undo |
| Flag, first for yourselves, then 5%, 25%, all | New behaviour |
| New beside old, switch the traffic | The server itself changes |

Decide **before** what makes you go back: twice the usual errors, slower by half, sign-ups down. Then nobody has to argue at that moment.

## Back

Go back first, look for the cause afterwards. Undo the flag, else the last version. If data was changed, going back may lose what came in since: know that in advance. Apps in stores cannot go back: stop the staged release, put the switch on the server.

## If it hurt

Write within two days: what happened, when, whom it touched, why it was possible, what noticed it, what changes, who does it by when. About the system, not about someone's fault.
