---
name: show-frontend
description: Review frontend changes by running the app locally on mock data and opening every changed UI in Chrome tabs, with no outbound network access. Use when the user wants to see, review, or check the UI after a change, says show-frontend, or asks for all UI or all tabs; do not use for backend-only changes or for deploying anything. [NIU]
metadata:
  author: NiuNiu Tang
  version: "0.1.0"
---

# Show Frontend (NIU)

Make the user's review of a frontend change visual. Run the app locally, fill it with mock data, and open every UI the change touches in Chrome so the user can judge whether each one is right.

Two rules sit above everything else:

1. **Fully local.** No request leaves this machine: no external API, database, email, message, webhook, analytics, font or CDN call, and no LLM call. Only `localhost` / `127.0.0.1`.
2. **Show everything the change touches.** Any UI affected by the change must be reachable and shown. Do not skip a page because it looks minor.

## Modes

Pick the mode from the user's words. Default is **Mode 2**.

| Mode | Name | Use when the user says |
| --- | --- | --- |
| 1 | All UI | "all UI", "all tabs", "全部 UI", "全部 Tab", "模式一", "mode 1", "mode one", or "the other mode" / "另一种模式" |
| 2 | Key UI (default) | anything else, including no mention of a mode |

* **Mode 1 (All UI):** open one Chrome tab per UI state in a single tab group. Every page, and every meaningful state of it (empty, loading, filled, error, success, modal open, mobile width when the change touches layout), gets its own tab. The user reviews by clicking through tabs; no interaction is required.
* **Mode 2 (Key UI):** open only the key tabs: the entry point of each changed flow, plus the main page of each changed area. The user (or you, on request) clicks through, and the app's real logic carries them to the next screen. Do not pre-open the downstream states.

In both modes the app must follow its original logic: a click leads where it would lead in production. Mocking replaces data and outside services, never the app's own behavior.

## Workflow

### 1. Find what changed

Read the diff (`git diff`, `git status`, and the branch's commits if relevant). List every changed or added component, page, route, style, token, layout, and copy string. Then trace upward: which pages render those components, and which flows lead to them. Write the result as a short list of **UI targets** (route or entry, state, why it is affected). Use it as the checklist for the rest of the run.

If the diff has no frontend impact, say so and stop. Do not invent a UI to show.

### 2. Set up a local-only environment

Start from the project's own dev command and README. Then make it safe before the first run:

* **Config:** use a separate env (for example `.env.show-frontend`, git-ignored) with dummy values. Do not load the project's real `.env`, production URLs, or real keys. Set API base URLs to local mock endpoints.
* **Database:** use a throwaway local one (SQLite file, local container, in-memory, or a temp database on localhost). Never point at a remote or shared database. Seed it with mock data covering the UI targets, including edge cases: empty lists, long text, many rows, errors, permission differences.
* **External services:** replace each one with a local stub or fake behind the same interface: payments, auth providers, email, SMS, storage, maps, search, analytics, webhooks. Outgoing email or messages go to an in-app "outbox" page or a log, never out.
* **LLM and AI features:** never call a model. Return canned responses from a local mock, including a streaming mock if the UI streams.
* **Assets:** no CDN scripts, web fonts, or remote images. Use local copies or placeholders.
* **Hard guard (recommended):** make the guarantee enforceable, not just intended. Bind the dev server to `127.0.0.1`. Where possible run the app processes under a network deny rule (on macOS, `sandbox-exec` with `(deny network-outbound (remote ip))` allowing only localhost), or set a CSP of `connect-src 'self' http://127.0.0.1:* http://localhost:*` on the served pages.
* Keep mock code and seed data in a clearly separate place (a `show-frontend/` folder or a git-ignored override). Do not leave mocks mixed into production code paths. If a code change is unavoidable (for example a mock adapter switch), keep it behind an env flag and tell the user.

Stay on the user's machine only: do not push, deploy, or publish anything as part of this skill.

### 3. Run and verify the run is local

1. Start the app and the mock services.
2. Open the first page and check the browser's network requests. Every request must go to `localhost` or `127.0.0.1`. If anything else appears, stop, remove the cause, and reload before continuing. Check again after navigating to further pages.
3. Check the console for errors that the change could have caused.

### 4. Show it in Chrome

Use Claude in Chrome (`mcp__claude-in-chrome__*`; read the `chrome-browser` skill first if it is available, and load the tools in one ToolSearch call). Work only in tabs you create, in a tab group, and never in the user's existing tabs.

* **Mode 1:** create one tab per UI state from the checklist. Reach non-URL states (modal open, filled form, error banner) by scripting the app's real interactions with seeded data or by a mock-only query flag if the app has no other way. Name or order tabs so the user can tell them apart (route + state).
* **Mode 2:** create one tab per key entry point. Leave downstream screens for the user to reach by clicking. Make sure the seeded data makes each next step possible (for example an order that can actually be placed).

Take a screenshot of at least one tab per target to confirm it rendered and is not blank or showing an error page. If you are asked to drive a flow, only click inside the local app.

Never submit a form or click a button that could reach outside the local network. If a flow needs an external step (OAuth redirect, payment page), stop at the mock stand-in.

### 5. Report

Reply in the user's language, briefly:

* The mode used and why.
* The tab list: each tab, what it shows, and which change it covers.
* Anything not shown and why (for example a state that could not be reached locally).
* Which mocks and flags you added, where they live, and how to stop the servers.
* The result of the network check: confirmation that all requests were local.

Leave the tabs open and the servers running so the user can review. Only stop them when the user says they are done, then clean up throwaway databases and temp files you created.

## Boundaries

* No outbound network of any kind, no LLM calls, no real credentials, no real user data.
* Do not modify production data, remote databases, or external accounts.
* Do not change the code under review to make it look right. If something looks wrong, show it as it is and list it in the report.
* Do not commit or push mock setup unless the user asks; keep it git-ignored by default.
