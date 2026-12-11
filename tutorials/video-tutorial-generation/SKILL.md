---
name: video-tutorial-generation
description: Create reproducible narrated tutorial videos for web applications from real background-captured browser windows, scripted UI interactions, continuous cursor motion, scene-level TTS, subtitles, and deterministic Remotion rendering. Supports default single-take walkthroughs and optional step-by-step presentations. Invoke only when the user explicitly asks for this skill or explicitly asks for a narrated product walkthrough; never select it on your own initiative. Running it authorizes the paid text-to-speech calls it needs. [NIU]
metadata:
  author: NiuNiu Tang
  version: "0.13.0"
---

# Video Tutorial Generation (NIU)

Build a tutorial as a deterministic artifact from a JSON storyboard. Use real application states and repeatable motion; never synthesize the product UI with a video model.

## Invocation and authorization

Invoke this skill only on an explicit request: the user names it, or the user asks for a narrated walkthrough of their own product. Never start it on your own initiative, and never read a passing mention of demo videos, screenshots, or product tours as a request for it.

That explicit request is also the authorization for the paid narration calls. While the skill runs, generate the text-to-speech audio without asking for separate approval. It is still not a licence to retry endlessly: one fallback attempt per segment, then stop with a precise error.

## Output isolation and Git tracking policy

Never let Git track generated video artifacts unless the user explicitly specifies that the resulting video belongs under version control for an exact project purpose. By default, always place all produced assets (rendered MP4s, poster frames, recorded UI screenshots, TTS audio segments, build caches, and test logs) in a disposable temporary directory such as `Temp/` or `Temporary/`, and ensure it is covered by `.gitignore` to prevent accidental commits.

## Defaults

```yaml
tts_provider: AIHubMix
tts_model: eleven_flash_v2_5
tts_voice: XrExE9yKIg1WjnnlVkGX  # ElevenLabs Matilda, female
tts_fallback_model: gpt-4o-mini-tts
tts_fallback_voice: nova
tts_speed: 1.0
tts_endpoint: https://api.inferera.com/v1/audio/speech
tts_base_url: ${AI_HUB_BASEURL}
tts_api_key: ${AI_HUB_APIKEY}
rendering: Playwright + Remotion
timing: per-scene-audio
language: de
presentation: continuous
frame: browser
viewport: match-captured-window-pixels
fps: 30
codec: H.264
browser_state: clean
window_policy: new-window-per-run
tab_policy: run-owned
browser_control: chrome-extension
capture_mode: background-window
capture_shadow: false
task_label: true
camera: disabled
stage: disabled
caption_style: bar
foreground_control: allowed-when-needed
```

## Automation and foreground preference

For this user's tutorial workflow, prefer background DOM control and targeted window capture, and allow necessary foreground interaction through the documented Computer Use APIs. The user prefers complete automation over avoiding all foreground activity. Do not ask the user to click ordinary controls or handle routine file dialogs merely to keep the run in the background. Respect stricter instructions in the current task. Record foreground use, operate only task-owned windows, preserve the initial foreground application, and restore it after the run. This preference does not override tool security refusals, required authentication handoffs, or other higher-priority restrictions; never switch to native input to circumvent an operation explicitly denied by a tool.

## Presentation modes

- `continuous` is the default. Build the whole workflow as one uninterrupted walkthrough. Keep one cursor across scene boundaries, move it to each target before a click, and do not reset it when the underlying page state changes. Do not draw focus boxes, dim the page, or show numbered step cards. Captions may remain, but they should read as one continuous explanation.
- Treat cursor motion as a limited budget. The pointer stays still unless it is moving toward a control that will actually be clicked, or toward a control the current narration explicitly names. Do not wander, hover over empty space, sweep across lists, or add decorative transitions. If a scene has no click, leave the pointer parked at its previous position.
- A continuous video must render its synchronized pointer path from the storyboard actions. Never deliver a still-frame fallback that drops pointer motion; if the normal renderer fails, repair its rendering environment or stop with the specific blocker. Before delivery, inspect the video at scene transitions and click moments to confirm the pointer visibly travels between real targets and stays parked during narration with no action.
- Show a short, persistent current-task phrase in the upper-left of the video. Change it at scene boundaries to name what the viewer is doing, for example "Open Shortlists" or "Export CSV". Keep the phrase to a few words and make it readable without covering the control being demonstrated.
- Scale overlay typography with composition width. At a 1440px playback width, target 28px for the current-task phrase and 34px for subtitles; a 2880px render therefore uses 56px and 68px. Check a reduced playback preview rather than judging readability only at native resolution. Keep captions to two lines when possible.
- For method comparisons, set root `methodCard` with `label`, `title`, `status`, `detail`, and `accent` (strings or language maps). The renderer keeps it in the lower-left safe area above the subtitles. Use it to state the capture boundary honestly, such as whether the result includes browser chrome or whether the method takes foreground focus.
- `stepwise` keeps the original segmented presentation: a stable screenshot per scene, per-segment focus targets, optional cursor click cues, and visible scene transitions. Use it only when the user explicitly asks for discrete steps or a slide-like tutorial.
- Start every narrated tutorial with a brief host greeting before the walkthrough begins. For Chinese tutorials, use Lena as the host and open with: “你好，我是 Lena。在这一份教程中，我会带你使用【产品或功能】完成【教程目标】，并说明如何将结果导出为【目标格式或去向】。” Replace the bracketed phrases with the current tutorial topic; do not keep stale product or format names. For other requested languages, translate this same concise greeting and retain Lena as the host. Add the opening as a narration segment at the start of the first scene, with a matching short task label, without introducing a title card or interrupting the continuous presentation.
- Scene records still exist in continuous mode as internal state changes. They are not user-facing chapters. Prefer direct cuts between captured UI states to avoid black flashes; use a crossfade only when it blends overlapping footage without exposing black. Never restart the cursor or repeat the same click because a new scene begins.

### Dynamic camera and studio stage (optional)

Keep the default static full-window walkthrough (`camera` and `stage` disabled) unless the user asks for dynamic zoom/pan motion or a SaaS product-demo look (for example smooth zoom-ins on controls, panning between zoomed regions, and zoom-outs to an overview). When requested, layer these additive storyboard options on top of `continuous` (or `stepwise`) without removing pointer continuity:

- **Camera zoom and pan (`camera`)**: Set root `camera: { "enabled": true, "mode": "auto" | "manual", "defaultZoom": 1.85, "transitionDuration": 0.65, "motionBlur": 0.25 }`.
  - In `auto` mode, the renderer automatically zooms into each click/move target, pans between nearby controls in the same scene, and pulls back to `1.0` on overview scenes or scenes that open with a pause before the first interaction. Override any specific scene with `scene.camera` or any individual action with `action.zoom` (for example `1.0` to pull back or `2.2` for tight detail).
  - In `manual` mode, author `scene.camera` keyframes (anchored via `syncWith`, `actionId`, or `at` seconds) or `type: "zoom"` actions.
  - Keep camera transitions purposeful and rhythmic: overview (`1.0×`) when a new page or modal appears → zoom in (`1.6×–2.3×`) on the active menu, drawer, or field → smooth pan across related fields → zoom out (`1.0×`) for completion summaries or major context switches.
  - The renderer transforms the UI and pointer together in composition coordinates and compensates pointer scale so coordinates never drift and the cursor stays sharp when zoomed.
- **Studio stage backdrop (`stage`)**: When a clean floating card presentation is desired (typically paired with `frame: "page"`), set root `stage: { "enabled": true, "padding": 48, "borderRadius": 18, "shadow": true, "background": "studio-light" }`. This wraps the captured UI inside a rounded card with soft elevation over a clean gradient backdrop with subtle corner accents.
- **Clean showcase overlays**: Use `theme.captionStyle: "pill"` (with optional `theme.captionBg` or `theme.accent`) for compact accent-tinted subtitle pills and short clause-level segments. Set root `taskLabel: false` only when the user wants a clean showcase without the upper-left current-task pill; leave `taskLabel` enabled (`true`) for standard tutorials.

## Capture, framing, and no flicker

Rules that always apply: a delivered video has no flicker (no blank or mis-tiled frame, no blinking overlay), and frame-level inspection is the gate, not just watching it. Render at most 1920 wide with a single render worker. Capture a target-window asset in the background, keep one run-owned browser window, and follow the browser-framing rules. Read [references/capture-and-rendering.md](references/capture-and-rendering.md) before capturing or rendering; it has the measurements, framing rules, preferred control path, and known limitations.

## Authentication, credentials, and data

Rules that always apply: use the user's existing browser profile in one new window; if login, passkey, CAPTCHA, SSO, or consent appears, pause and hand control to the user, and never enter or reuse stored credentials automatically; never render real business data, use mock or demo data and stop to ask if none exists. Read [references/auth-credentials-data.md](references/auth-credentials-data.md) for the full handoff, credential, and fixture rules.

## Workflow

Read [references/execution-troubleshooting.md](references/execution-troubleshooting.md) before connecting the browser. It covers browser-capability discovery, staged calls with sufficient tool lifetime, sandbox-aware capture permissions, window ownership, and the difference between planning and capture readiness.

For a requested automated tutorial, verify supported control for every required operation before recording or paid narration. Include browser chrome, extension removal and installation, native file dialogs, tab activation, and hiding the bookmarks bar when the requested workflow needs them. Window creation and HTTP(S) DOM control alone do not prove that extension management is supported. If a core operation is unsupported or explicitly denied, report the exact capability gap once and stop the automated run; do not silently replace it with repeated manual recording handoffs. Preserve the separate required handoffs for authentication, CAPTCHA, and permission prompts. A user may explicitly choose a partly manual workflow, but never assume that choice from general authorization to operate the browser. Do not bypass a tool's security rejection to satisfy automation coverage.

1. Inspect source and routes to trace the requested workflow. Do not create accounts, seed data, automate login, or require interactive recording.
2. Create `storyboard.json` as the single source of truth. Follow [references/storyboard-schema.md](references/storyboard-schema.md), give every continuous scene a short `task` phrase for the upper-left status label, draft concise narration with [references/narration-guidelines.md](references/narration-guidelines.md), then run `validate` and `doctor`.
   For a browser-extension tutorial intended for first-time users, include the installation prerequisite: download and extract the package, open extension management, enable Developer mode when needed, load the extracted folder, and check that the extension is enabled. Explain toolbar pinning when useful. Omit installation only when the user explicitly scopes the video to an already-installed workflow.
3. Open one new Chrome window in the user's existing browser profile. Prefer the extension `management.windows.create({focused:false})` path, claim its initial tab, and operate through `tab.playwright`. Use the `new-window` AppleScript fallback only when the extension management capability is unavailable. Keep all task tabs inside the run-owned window. Prefer background control and targeted capture; use permitted foreground control when needed under the foreground preference. Never route page images through a second browser or replay screenshots. In continuous mode, treat the entire workflow as one visible take even though the renderer stores intermediate states internally.
4. Generate narration per phrase at normal speed by default, concatenate it per scene, and use measured segment durations for subtitles and synchronized actions. Read [references/tts-and-timing.md](references/tts-and-timing.md) before changing provider or pacing behavior.
   Before any paid narration, run `doctor <storyboard> --stage captured` after all real assets and pointer coordinates exist, and `node scripts/check-render-runtime.mjs` to test the renderer process. The default `--stage preflight` is for planning and may report `captureReady: false`; structural validity is not recording completion. The unified build runs both gates automatically.
5. After every screenshot recapture, recalibrate every click against the new full-window asset. Render with `render-tutorial.mjs`. In `continuous` mode, keep one persistent cursor, move it only to targets that will be clicked or that the narration explicitly introduces, and omit focus boxes and step cards. Leave it stationary through scenes without interaction. At each click time, extract a frame and verify that the pointer tip sits on the center of the real control. In `stepwise` mode, apply the legacy whole-segment focus behavior. Follow [references/animation-guidelines.md](references/animation-guidelines.md).
6. Run `inspect-output.mjs` and fix every reported error before delivery. Check tail bursts/clipping, timeline continuity, subtitle coverage, viewport, H.264 encoding, and audio/video duration.
7. Close only the run-owned window after the build is complete. If using the extension path, close its final claimed tab with `tab.close()`; otherwise use `close-window --chrome-window-id ...`. Never use Computer Use to focus or close it. Verify that the user's pre-existing Chrome windows are still open and unchanged. Do not reuse the run-owned window in a later tutorial run.

## Commands

The runtime is self-contained in this skill directory. Use the unified entrypoint from any working directory; it resolves Playwright, Remotion, React, and Chromium from the skill itself. Point `--output` at the target project's disposable tutorial build directory. Window capture is a separate macOS utility and does not open a browser window.

`package.json` and `package-lock.json` are the committed dependency declarations. Never commit `node_modules/`; it is excluded by this skill's `.gitignore`. After cloning or moving the skill to a new machine, prepare the local runtime once:

```bash
npm ci
npm run setup
```

The setup command installs Playwright Chromium below this skill's own `node_modules` rather than a project or global dependency directory.

```bash
node scripts/tutorial-video.mjs build /path/to/storyboard.json --base-url http://127.0.0.1:3000 --output /project/tutorial-output
node scripts/open-browser-window.mjs --url https://app.example.com
node scripts/capture-window.mjs list --app "Google Chrome"
node scripts/capture-window.mjs capture --window-id 123 --output /project/tutorial-output/screenshots/scene-001.png
node scripts/tutorial-video.mjs close-window --chrome-window-id 456
```

German is the default. Use `--language en` for one alternate language or `--languages de,en,zh` for batch output. Use `--scene`, `--force`, `--reuse-screenshots`, `--update-baseline`, `--theme`, and `--pricing` only when needed. Individual `validate`, `doctor`, `capture`, `voice`, `render`, and `inspect` subcommands support resuming. Add `--mock` in tests so no API credit is consumed.

`capture-window.mjs` is deliberately separate from `capture`: the latter prepares browser state and copies full-window assets, while the window utility records the already-open native window without changing focus. `open-browser-window.mjs` returns both Chrome's AppleScript window ID and the macOS CGWindow ID; keep both. Close only with `close-window` and the Chrome window ID. Pass `--shadow` only when a design explicitly needs the macOS shadow effect.

## Safety and failure behavior

- Read credentials only from `AI_HUB_BASEURL` and `AI_HUB_APIKEY`, loaded from the `ENV` file in this skill directory. Never print, persist, interpolate into generated files, or commit them.
- Real TTS generation is a paid external operation, and running this skill is the user's authorization for those calls. Generate the narration audio without asking again, but never place calls outside an explicitly requested run and never retry in a loop.
- On primary TTS failure or failed audio quality checks, try the fallback once and record the actual model and voice in the manifest. Do not silently loop.
- Stop with a precise scene/action error when a selector, page load, dependency, codec, or API response is invalid. Do not guess coordinates unless the storyboard explicitly provides them.
- Resolve capture failures through supported sandbox authorization and task-window controls. Restore a minimized or off-screen task window through permitted foreground automation when necessary. Missing Screen Recording permission, an ambiguous target, or inconsistent dimensions must be resolved before accepting assets. Never bypass a tool security refusal.
- Resolve Playwright, Chromium, Remotion, and React from this skill's own installed runtime. Require system `ffmpeg` and `ffprobe`; report missing tools clearly.

## Deliverables

Produce the finished video, its subtitle track, a poster frame, a build manifest, quality and build reports, per-scene and per-segment audio, the captured screenshots, visual diffs, baselines, and a disposable build cache. Do not prescribe the file names; treat them as an internal detail of the output directory. Keep all build state inside the output directory.

Report results by artifact role and by the output directory. Never state the names of the produced files in the response.

## Humanize the wording

**Mandatory step.** Before any paid text-to-speech call, the narration and subtitle script must go through the `humanizer` skill: call it with the Skill tool (`humanizer`, embedded mode, return only the final text) and use its result. Doing the check in your head does not count; do not make any TTS call with a script that has not been through the Skill call. Keep UI labels, scene structure and timing constraints unchanged. If the Skill call fails or the skill is unavailable, say so explicitly in your reply and only then continue.
