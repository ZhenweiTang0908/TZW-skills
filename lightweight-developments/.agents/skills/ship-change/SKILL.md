---
name: ship-change
description: Merge, deploy, run a migration, or roll out a change, including triggering and watching the CI/CD pipeline, only after explicit user authorization for the exact version and environment. Quick target checks, a rollback plan, a simple post-deploy check, and a short health report. Implementation or passing tests never imply shipping permission. [NIU]
metadata:
  author: NiuNiu Tang
  version: "0.3.0"
---

# Ship Change (NIU)

Get an already implemented change into the authorized environment, with a way back. Keep it fast: confirm, deploy, check once, report.

## Use when

The user explicitly asks to merge, release, deploy, run a migration, or roll out a named version to a named environment.

## Do not use when

- The user only asked to implement, test, review, or prepare a release.
- The version or environment is ambiguous. Ask one short question instead.

## Process

1. **Confirm the target (quick look, no test runs).**
   - Version: the exact commit or tag is the one intended; the worktree is clean; it is pushed.
   - Environment: the host, project, or cluster you are about to touch is the named one.
   - CI status of that commit: already green. Read it; do not re-run test suites yourself.
   - Migrations: whether there are any, and in which order they run relative to the code.
2. **Fix the rollback before deploying.** One or two lines: how to go back (previous image or tag, `git revert` and redeploy, migration down script) and when to do it. For an irreversible migration, a backup or snapshot must exist first; otherwise stop.
3. **Deploy** with the project's normal mechanism.
   - If deployment runs through CI/CD (GitHub Actions, etc.), trigger it if needed and watch the run until it finishes. On failure, read the failing job's log and report the cause; do not patch production by hand.
   - If deployment is manual (SSH, Docker Compose, nginx), run the documented commands and wait for them to finish. Submission is not completion.
4. **Simple post-deploy check.** One or two signals, not a test suite: the service responds (health endpoint or home page returns 200), the running version is the new one, and no new errors appear in the last minutes of logs. If the change was user-visible, hit that one page or endpoint once.
5. **Report** in the short format below. If the check failed, roll back per step 2 unless the user said otherwise, and say so.

## Output

Five lines in the response, no file required:

```text
Version:     <commit/tag> → <environment>
Deploy:      <mechanism>, <CI run link or command>, <done/failed>
Check:       <what was checked> → <ok/failed>
Health:      <ok / degraded: one-line reason>
Rollback:    <how>, <used: no/yes>
```

Save it with [the shipping report template](assets/shipping-report-template.md) only when the user asks for a record.

## Permissions and safety

Authorization must name the version, action, and environment, and covers only that. Authorization to implement, test, commit, or ship to another environment does not transfer. Never change production data outside the release or migration itself.

## Stop

Stop and report on: wrong or unknown version, wrong environment, red CI on that commit, no rollback path for an irreversible change, or a failed deploy. Do not improvise production fixes.

## Routing examples

- Use: "Deploy main to the ismism server and check the home page."
- Do not use: "The change is ready." This is not shipping authorization.
- Borderline: "Prepare it for release" permits step 1 and a rollback note, not deployment.

— NiuNiu Tang
