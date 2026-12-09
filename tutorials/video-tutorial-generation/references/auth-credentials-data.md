# Authentication, credentials, and data

Moved out of SKILL.md. Covers login handoff, credential handling, and mock data rules.

## Authentication and handoff

Use the user's existing browser profile when the walkthrough depends on an existing session. Every run opens one new window inside that profile; a separate temporary profile is not a substitute because it loses the user's cookies and login state.

- The browser-control layer may create a dedicated tab, select it, remove it, or place it in a task tab group inside the run-owned window. Those are control actions, not side effects of `capture-window.mjs`. Keep the workflow tabs in the one new window and use the same window ID for the run.
- The target tab must be active before a full-window capture. Make the tab active through the browser-control layer; keep the OS window behind the user's current work when possible.
- Before recording, check whether the page is authenticated. If a login, passkey, CAPTCHA, SSO prompt, or consent screen appears, pause automation and hand control to the user. Do not capture the login page and do not enter or reuse stored credentials automatically.
- After the user finishes signing in, wait for the intended application state, confirm the same browser window, and capture a fresh asset. Never use a pre-login screenshot as if it represented the authenticated state.
- If Chrome was not running at the start, launching the existing profile may make a window visible. Disclose that one-time setup step; do not claim the whole run was background-only.
- Keep credentials, recovery codes, tokens, and login-page frames out of storyboards, screenshots, logs, build reports, and the final video.

If authentication expires mid-run, stop at the last stable application state, perform the handoff, then resume from a newly captured asset. Do not try to mask a stale session with screenshots from another tab or profile.

Credentials come from the `ENV` file in this skill directory; real environment variables win.

## Credentials

This skill keeps its own environment variables in the `ENV` file at the skill root. Always use that file for `AI_HUB_BASEURL` and `AI_HUB_APIKEY`; do not assume the variables are already exported in the shell.

```env
AI_HUB_BASEURL=https://api.inferera.com/v1
AI_HUB_APIKEY=your-key
```

`generate-voice.mjs` loads this file before any provider call, so `build`, `voice`, and `--mock` runs work without exporting anything manually. One `KEY=VALUE` per line, `#` starts a comment, optional surrounding quotes are stripped, and blank values are ignored. A variable that is already set in the real environment wins over the file, which is what CI and automated tests should use.

`AI_HUB_BASEURL` is the API base and `AI_HUB_APIKEY` is the bearer token. Speech is posted to `https://api.inferera.com/v1/audio/speech` with `Authorization: Bearer`, `Content-Type: application/json`, and a body of `model`, `voice`, `input`, `response_format: "wav"`, and `language`. The runtime appends `/audio/speech` to the base and normalizes the common spellings, so `https://api.inferera.com`, `https://api.inferera.com/v1`, and the full endpoint all resolve to the same URL. Keep the base in the file instead of hard-coding the endpoint in a project.
Never commit, print, paste, or copy values from `ENV` into storyboards, manifests, logs, or any other file. The file is listed in this skill's `.gitignore` and is expected to exist only on the machine that runs the build.

## Data and fixtures

A tutorial must never render real business data. Default to mock data: a local fixture this skill installs before the page loads, the project's own demo mode, or data the user explicitly named for this walkthrough.

- Prefer the project's demo mode or local seed script. When it has none, author a fixture in the storyboard and let the capture install it before the app boots.
- Keep mock values obviously fake, deterministic, and rich enough to demonstrate the workflow. Never use real names, emails, customer records, totals, identifiers, or production screenshots.
- Never point capture at production data, a live tenant, or a customer account, and never read production records to build a fixture.
- If the workflow cannot be shown without data and neither a mock source nor explicit user-provided data exists, stop and ask for it instead of continuing.

Storyboards declare browser-side mock data through root `fixtures`; see [storyboard-schema.md](storyboard-schema.md).
