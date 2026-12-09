# Capture and rendering

Moved out of SKILL.md. Covers flicker prevention, browser framing, and background window capture.

## No flicker

A delivered video must have no flicker: no blank or single-color frame, no frame that shows a broken or tiled copy of the UI, and no overlay that blinks off and back on. Flicker usually lasts one frame, so watching the video is not enough to catch it; frame-level inspection is the gate.

- Render with at most 1920 width and a single render worker. When Chrome renders a large page (for example a 2880×1806 Retina capture) with several frames in parallel, it sometimes returns a blank page or a mis-tiled copy of the top-left corner, at random frames. Measured on one 139 s tutorial:
  - 2880 wide, 4 workers: 7–8 flash frames.
  - 1920 wide, 4 workers: 1 flash frame.
  - 1920 wide, 1 worker: 0 flash frames, and it rendered faster than the 2880 run.

  `render-tutorial.mjs` defaults to `--max-width 1920 --concurrency 1`. Do not raise either one to make the render faster or to match a high-DPI capture. Keep capturing at native resolution, since downscaling at render time stays sharp.
- Do not fix flicker with software GL (`--gl=swangle`). It was tested and made the tiled frames more frequent.
- Keep every screenshot mounted for the whole composition and switch scenes by opacity (the renderer's `ScreenStack`). Do not mount a new `<Img>` per scene.
- Captions and overlays do not fade at seamless boundaries. When a caption is followed directly by the next one, inside a scene or across a scene cut, it switches without fading out and back in; otherwise the caption box disappears for a frame. Fade only where there is a real gap.
- Scene cuts are direct cuts over captured UI. Never fade through black or an empty background.
- Changing render flags (scale, GL, concurrency) must change the render cache key. Otherwise the old flickering video is silently reused.
- `inspect-output.mjs` scans every frame and fails on a flat frame (no detail) or a single frame whose brightness differs sharply from both neighbours. A run with any flicker finding is not deliverable: find the cause, re-render, and re-inspect. Never deliver while a flicker error is waived, and do not raise the thresholds to pass a video.
- When the scan flags a frame, extract that frame together with the frames on either side (`ffmpeg -vf "select='between(n,N-1,N+1)'"`) and look at them before changing anything. A blank or tiled frame is a render-capture problem; a caption or highlight that vanishes for one frame is an overlay timing problem.

## Browser framing

- Open a new Chrome window in the user's existing browser profile for every Skill run. The new window may contain multiple tabs, but every tab opened, closed, or selected during the run must belong to that run-owned window. Hide the bookmarks bar and do not use the user's existing work window.
- Launch the new window in the background when the platform permits it, then keep that same window and record its ID before adding workflow tabs. Never substitute a temporary browser profile when the workflow needs existing login state.
- Load the real website in that same browser window, perform the real interaction there, and capture that exact window directly at each required state. The webpage, login state, tabs, address bar, toolbar, extensions, and pointer target must all belong to the same live browser window.
- Never display a previously captured page image inside another browser and then screenshot that browser. Never rebuild a browser scene from a page screenshot, even when the outer browser chrome is genuine. Keep every browser-window capture genuine. Do not show the automation pointer in the finished video.
- `frame: browser` is the default for continuous walkthroughs. The composition viewport should match the full browser window, including tabs and the address bar when available. Use the captured pixel dimensions; a 1440×903 logical window on a 2× display is normally a 2880×1806 composition. Do not shrink the whole window into a 16:9 content card.
- Playwright page screenshots contain the page viewport, not native browser chrome. They are not valid assets for `frame: browser`. Provide a `scene.asset` path to a direct system capture of the same live browser window in which the website is actually loaded and operated.
- `frame: page` is available for embedded apps or when browser chrome is intentionally excluded. In that mode the composition may use the page viewport only; do not letterbox it into a smaller preview.
- Never present a cropped page fragment as if it were the full browser. Keep whole-window context unless the user explicitly asks for a detail close-up.

## Background window capture

For `frame: browser`, use background targeted window capture as the standard on macOS. Control and capture are separate decisions. Prefer documented browser DOM operations; necessary foreground interaction is allowed under the foreground preference above. Continue to capture the genuine task window by ID, and avoid activating it merely for a screenshot when background capture works.

1. Open one new Chrome window in the user's existing profile with `new-window`. The helper uses `open -g -n`, restores the previously frontmost app immediately, and returns both the macOS `windowId` and Chrome `chromeWindowId`. The window may contain multiple run-owned tabs. Keep it unminimized.
2. Record both identifiers before the first scene. The CGWindow ID is fixed for capture; the Chrome ID is used only to close that run-owned window. If the run creates another window, enumerate again and record both new IDs.
3. Create or select tabs only through the browser-control layer. Tabs may be added, removed, or changed freely when they belong to this run-owned window. After each stable UI state, capture by the macOS `windowId`. Use `capture-window.mjs`, which calls `screencapture -l`, omits the shadow by default, reads the output dimensions, and never activates the target OS window.
4. Capture the complete on-screen window even when another app is in front. The target may be occluded by the active app; it must not be minimized or moved off-screen.
5. Recalibrate every pointer coordinate against the newly captured window. Reject a capture whose dimensions differ from the storyboard viewport multiplied by the display scale.
6. At the end of the run, close only the run-owned Chrome window with `close-browser-window.mjs`, using the Chrome `chromeWindowId` returned by `new-window`. The close command restores the previously frontmost app and must not call Computer Use.

The native screenshot shows the window's currently active tab. The Skill may select its own tab through the browser-control layer, so it can deliberately switch among run-owned tabs without clicking the browser chrome or raising the OS window. Do not change tabs belonging to the user's other windows.

```bash
node scripts/open-browser-window.mjs --url https://app.example.com
node scripts/capture-window.mjs list --app "Google Chrome"
node scripts/capture-window.mjs capture --window-id 123 --output captures/01-dashboard.png
node scripts/close-browser-window.mjs --chrome-window-id 456
```

Define the intended target in root `capture` and, when a workflow needs a different window, override it on a scene with `captureTarget`. Full-window scenes still reference the resulting file through `scene.asset`. The capture stage must stop when a browser-framed scene lacks an asset; silently falling back to a Playwright page screenshot is invalid.

Use `--app` when listing windows and do not persist a full unrelated window list; window titles can contain personal or business information. The run-owned window ID is fixed for that run. Record it once and do not reuse it in a later run.

The first use may require Screen Recording permission for the terminal or host that runs Codex. If `screencapture` fails, first distinguish sandbox restrictions from macOS permission as described in the troubleshooting reference. Foreground activation does not grant missing Screen Recording permission. Restore a task window when needed only through permitted controls, and never bypass an explicit security refusal.

### Preferred control path

When the connected Chrome extension browser exposes the `management` capability, use it for the whole interaction instead of Computer Use:

1. Call `browser.capabilities.get("management")`.
2. Create a blank window with `management.windows.create({ focused: false, state: "normal", width: 1440, height: 903 })`.
3. Read its initial tab ID from `management.windows.getAll({ populate: true })`, then claim it with `browser.user.claimTab(String(tabId))`.
4. Navigate with `tab.goto(url)` and prefer `tab.playwright` locators, `fill`, `click`, and keyboard actions. Use documented foreground Computer Use for necessary interactions not covered by the available DOM control, subject to the foreground preference and tool policy.
5. Compare Chrome windows before and after creation to find the new macOS CGWindow ID, then capture that window with `capture-window.mjs`.
6. Close the claimed tab with `tab.close()` when it is the only tab; this closes the run-owned window without bringing it forward. Verify the window no longer appears.

The extension API policy blocks `data:`, `chrome://`, and `chrome-extension://` in `tab.goto`. Use a fresh HTTPS page for the walkthrough. If a required browser-management surface cannot be reached through the extension, stop and report it rather than switching to Computer Use by default.

### Known limitations

- `capture-window.mjs` is a capture primitive, not a browser controller. It does not select a tab, navigate, click, or fill a form. The extension control channel must put the intended state in the target window first.
- One `screencapture -l` call captures one window. A system file picker, permission sheet, or another application dialog is a separate window; capture it with its own `captureTarget`, or use `frame: page` for that scene. Do not splice it onto a browser screenshot.
- The implementation is intentionally macOS-only and requires Screen Recording permission. This is the supported environment for this Skill.
- The build command still requires the operator to obtain each scene asset with `capture-window.mjs` before `capture`/`render`; it does not infer a live browser window from `capture` metadata automatically. This is intentional because switching state requires a control channel.
- Automated checks can verify dimensions and declared capture mode, but cannot prove that a browser screenshot was not composited elsewhere. Keep the live-window capture rule and spot-check transition/click frames.

The preferred extension path avoids foreground takeover for normal page control and capture. For routine system dialogs and browser chrome, use permitted foreground automation when needed rather than assuming a manual handoff. Required authentication handoffs and explicit security refusals still apply. Disclose foreground use in the run report. The `new-window`/`close-window` AppleScript utilities are fallback tools for environments without the extension management capability; they restore focus after window creation and closure.
