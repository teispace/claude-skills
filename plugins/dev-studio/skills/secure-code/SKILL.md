---
name: secure-code
description: Checks the user's own code, settings and packages for security holes and fixes them - access control, injection, secrets, uploads, sessions, dependencies, AI features. Use when someone asks for a security review or audit, hardening before launch, whether code is safe, or handles a leaked key. Not for attacking systems of others, and not for general code review.
---

# Secure the code

For code the person owns or may test. Look from the attacker's side: what is worth taking, who can reach it, what stops them? Then close the gap with the smallest solid change.

## 1. Draw the map

Read before you search. Write down:

- **What is worth protecting**: accounts, money, personal data, keys, the ability to run code.
- **Doors**: every route, form, upload, webhook, queue, file, command line option, admin page, model tool.
- **Who may do what**, and where in the code that is decided.
- **Outside parts**: packages, services, CI, cloud rights.

## 2. Look door by door

For each door follow the input to where it acts. The list with what to look for and how to fix it is in [references/holes.md](references/holes.md). Begin with these, which do most harm in ordinary web projects:

1. **Someone else's record.** Change the id in the request. Does the server check that this record belongs to this person? In each route, also the export, the old API and the background job?
2. **Input that becomes code**: SQL, shell, HTML, a path, a template, a server address to fetch.
3. **Secrets** in the code, in its history, in the built JavaScript, in logs.
4. **Sign-in**: reset links, sessions that do not end, no limit on tries.
5. **Packages** with known holes in parts you use, and install scripts.
6. **Settings**: debug on, storage open to all, CORS that mirrors every origin, default passwords.

Tools help and do not decide: `npm audit`, `pip-audit`, `osv-scanner`, `gitleaks`, `semgrep`, and CodeQL. Use what the project has. Ask before you install one.

## 3. Prove without harm

A finding needs a way from the door to the damage. Show it with a test or a request against a **local copy with made-up data**. Never against production, never on others' accounts, and never by loading real data to prove a point. If a check in front stops it, it is not a hole. What you could not prove goes to a list of its own.

## 4. Fix

At the root: one place that decides on rights, queries with parameters, a list of what is allowed. Write the test that shows the attack failing. Do not write your own encryption or sign-in; use what the framework has. Search for the same pattern elsewhere.

**A leaked key**: withdraw it and make a new one **first**. Then look in the service's log for use, then take it out of the code. Rewriting history does not make a key safe again. The person does the withdrawal.

## 5. Report

| Weight | Hole | Way in | Damage | Fix |
| --- | --- | --- | --- | --- |

Weigh by how easy it is and what is lost. Then what you did not look at. Never write "secure": write what was checked. If the code is public, keep open holes out of public issues; use a private report. For payment, health or many people's data suggest an outside test.

Holes in someone else's software go to its makers in private, by their security policy.
