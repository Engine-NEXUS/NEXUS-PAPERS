# Reverse Engineering macOS Siri UI & Floating Overlay Architecture for NEXUS

**Date:** 2026-11-26  
**Target OS Observed:** macOS `27.2.1` (Build `26B131`, arm64e)  
**Scope:** Static + runtime reverse engineering of macOS Siri (`Siri.app`, `Siri AI.app`, `SiriNCService.xpc`, and private UI frameworks) and an implementation blueprint for NEXUS (`macos/src-tauri/`).

---

## 1. Methodology, Evidence Sources & Limitations

All findings in this paper were collected directly on the target macOS `27.2.1` (`26B131`) system using:

| Source / Tool | Targets Inspected | What Was Established |
|---|---|---|
| `rea` CLI `6.10.1` (`decode-interface-builder`) | `/System/Library/CoreServices/Siri.app`, `/System/Applications/Siri AI.app`, `SiriUI.storyboardc` | Storyboard/NIB scenes, outlets, actions (`closeButtonTapped:`, `SiriUISiriView` initial bounds `{120, 84}`) |
| `rea` CLI `6.10.1` (`inspect-native-dispatch-metadata`) | `Siri`, `SiriNCService`, `Siri AI` executables | ObjC class definitions, properties, ivars, method addresses, Swift dispatch slots & conformances |
| `rea` CLI `6.10.1` (`trace-dylib-resolution`) | `Siri.app`, `Siri AI.app` | Complete private framework dependency graphs (`SiriUI`, `SiriSharedUI`, `CampoUIInternal`, `SpotlightUIInternal`, `AssistantIslandClient`, `SkyLight`, `ViewBridge`) |
| `otool -arch arm64e -tv` + `__objc_stubs`/`__objc_selrefs` decoding | `SiriUXPresentationWindow`, `RemoteViewBridgeServiceWindow` | Exact `NSPanel` init flags, `setLevel:`, `setCollectionBehavior:`, `CGSSpaceCreate`, `CGSSpaceSetAbsoluteLevel`, `CGSShowSpaces` calls |
| `dyld_info -exports` + `xcrun swift-demangle` + ObjC runtime (`objc_copyClassList`) | `SiriUI`, `SiriSharedUI`, `SiriUICore`, `CampoUIInternal`, `CampoServices`, `AssistantUICore`, `AssistantIslandClient`, `SpotlightUIInternal` | All exported Swift types, ObjC classes, ivars, properties, and methods across the dyld shared cache frameworks |
| `dlsym` constant probe + `CGWindowLevelForKey` + `plutil -p` | `SiriUI`, `SiriSharedUI`, `SkyLight`, `Info.plist`, `fullScreenBannerBackground.materialrecipe`, `Localizable.loctable` | Exact numeric layout/spring constants, material blur recipe, and SkyLight Space level values |
| Live process & window inspection (`lsappinfo list`, `CGWindowListCopyWindowInfo`) | Running `Siri` (`777`), `SiriNCService` (`894`), `Siri AI` (`706`), `CampoRemoteService` (`738`), `Notification Centre` (`767`) | Live pre-warmed window bounds, `kCGWindowLayer = 23`, `kCGWindowAlpha = 0`, `LSUIElement` / `UIElement` status |

**Observed tool limitations (kept explicit):**
* `rea inspect-plist`, `rea inspect-macho`, and `rea inspect-asset-catalog` failed inside the sandboxed `xcrun` helper compilation phase (`Operation not permitted` writing `/var/folders/.../clang/ModuleCache`); plist and Mach-O structure were inspected directly with `plutil`, `otool`, `nm`, and `dyld_info` instead.
* `rea observe-native-ui` against `Siri AI.app` (PID `706`, window `20`) returned `process-identity-unavailable` (`Selected application does not expose a launch time`); live window geometry and layers were verified via `CGWindowListCopyWindowInfo`.

---

## 2. Two-Tier Process & App Architecture on macOS

Your Mac runs **two separate `LSUIElement` (`type = "UIElement"`) background apps** plus their XPC view services:

```
┌─────────────────────────────────────────────────────────────────────────┐
│ /System/Library/CoreServices/Siri.app  (com.apple.Siri, v3605.25.1)     │
│  • LSUIElement = true (no Dock icon, no Cmd-Tab entry)                  │
│  • HotKeysManager + CGEventTap + Siri.bundle (NSPrincipalClass =        │
│    SiriStatusMenu menu-bar extra)                                       │
│  • SiriUXAppDelegate: checks isCampoRoutingEnabled / isSAEEnabled       │
└───────────────┬────────────────────────────────────────┬────────────────┘
                │                                        │
   [SAE / Apple Intelligence ON]            [Fallback / Classic Siri]
                │                                        │
                ▼                                        ▼
┌────────────────────────────────────┐   ┌────────────────────────────────┐
│ /System/Applications/Siri AI.app   │   │ SiriNCService.xpc              │
│  (com.apple.campo, v3605.10.2)     │   │  (com.apple.SiriNCService)     │
│  • LSUIElement = true              │   │  • ViewBridge XPC ViewService  │
│  • BSServiceDomains:               │   │  • Hosted inside               │
│    com.apple.campo / .activation   │   │    SiriUXPresentationWindow    │
│  • Built on CampoUIInternal +      │   │    (: NSPanel) via             │
│    SpotlightUIInternal.FluidWindow │   │    RemoteViewController /      │
│  • Companion: CampoRemoteService   │   │    RemoteViewBridgeServiceWindow│
└────────────────────────────────────┘   └────────────────────────────────┘
```

### Routing Behavior Observed in `Siri.app`
From `SiriUXAppDelegate` strings and methods:
* Status bar **tap** (`_handleCampoStatusMenuPress:...`): `[Campo] Status menu tapped, invoking type to siri.` (`invokeTypeToSiri`).
* Status bar **hold past threshold** (`HotKeysManager.holdDelayInMS`): `[Campo] Status menu held past threshold, invoking talk to siri.` (`invokeTalkToSiri`).
* When `CampoActivationServiceHandler` is not initialized or disabled, `SiriUXAppDelegate` falls back to `SiriNCService.xpc` (`_invokeNCService:...`).

---

## 3. How Siri Floats Above Everything (Windows, Full-Screen Apps, Spaces & Lock Screen)

### 3.1 Accessory Activation Policy (`LSUIElement`)
Both `/System/Library/CoreServices/Siri.app/Contents/Info.plist` and `/System/Applications/Siri AI.app/Contents/Info.plist` declare:
* `LSUIElement = true` (observed in `lsappinfo list` as `type="UIElement"`).
* This corresponds to `NSApplicationActivationPolicyAccessory`, allowing Siri to present key windows (for Type-to-Siri keyboard input) **without activating a Dock icon, taking over the active app's menu bar, or switching the user out of a full-screen Space**.

### 3.2 Classic Siri Window: `SiriUXPresentationWindow : NSPanel`
Disassembly of `SiriUXPresentationWindow` (`0x10001d9b4..0x10001e47c` in `/System/Library/CoreServices/Siri.app/Contents/MacOS/Siri`) and `RemoteViewBridgeServiceWindow` (`0x10001fdc0..0x10001fe9c`) establishes the exact AppKit configuration:

| Property / Selector | `SiriUXPresentationWindow` | `RemoteViewBridgeServiceWindow` | Purpose |
|---|---|---|---|
| Superclass | `NSPanel` | `NSPanel` | Auxiliary floating panel semantics |
| `styleMask` | `0` (`NSWindowStyleMaskBorderless`) | `0x80` (`NSWindowStyleMaskNonactivatingPanel`) | Borderless; `0x80` prevents activating owning app on click |
| `backing` | `2` (`NSBackingStoreBuffered`) | — | Standard buffered backing store |
| `level` | `0x14` (`20`, `kCGDockWindowLevelKey`) | — | Above normal (`0`), floating (`3`), modal (`8`), utility (`19`) |
| `collectionBehavior` | `0x8` (`NSWindowCollectionBehaviorTransient`) | — | Ephemeral system overlay behavior |
| `opaque` / `backgroundColor` | `NO` / `NSColor.clearColor` | — | Fully transparent window surface |
| `hasShadow` | `NO` | — | Shadows rendered by inner views (`WindowContentShadow`), not window frame |
| `hidesOnDeactivate` | `NO` | `NO` | Stays visible regardless of which app is active |
| `movable` | `NO` | — | Custom drag handling (`didStartDraggingWindow`, `mouseDraggedInWindowedMode:`) |
| `releasedWhenClosed` | `NO` | — | Window instance reused across invocations |
| `canBecomeKeyWindow` | `YES` (`mov w0, #1`) | `YES` (`mov w0, #1`) | Accepts keyboard focus for Type-to-Siri |
| `canBecomeMainWindow` | `YES` (`mov w0, #1`) | — | Panel focus eligibility |
| `floatingPanel` | — | `YES` | Floating panel z-order behavior |
| `canHostLayersInWindowServer` | — | `YES` | Out-of-process `ViewBridge` `CALayer` hosting |
| `contentView.superview.wantsLayer` | — | `YES` | Layer-backed root for Metal / CoreAnimation effects |
| `_shouldAutoFlattenLayerTree` | — | `NO` | Preserves live visual effect / Metal layer tree |

### 3.3 Why It Appears Above Full-Screen Apps & the Lock Screen (SkyLight `CGSSpace`)
In `SiriUXPresentationWindow.setupCGSSpaces` (`0x10001ddcc`) and `setSpaceLevelRaised:` (`0x10001dfcc`):
1. Siri obtains `CGSMainConnectionID()` and creates a private SkyLight Space via `CGSSpaceCreate(cid, 1, optionsDict)`.
2. It binds the window to that private Space via `CGSAddWindowsToSpaces` and shows it via `CGSShowSpaces`.
3. It sets the Space's absolute level via `CGSSpaceSetAbsoluteLevel`:
   * Default: `kSLSSpaceAbsoluteLevelDefault` (`0`)
   * Raised (lock screen / shield active, observed via `com.apple.shieldWindowRaised` & `SRFLockStateNotifierDidLockDeviceNotification`):
     * `kSLSSpaceAbsoluteLevelScreenLock = 300` (when `AFDeviceSupportsSystemAssistantExperience()` is true)
     * `kSLSSpaceAbsoluteLevelNotificationCenterAtScreenLock = 400` (legacy mode)
4. Modern `Siri AI.app` uses the exact same pattern inside `SpotlightUIInternal`:
   * `SpotlightUIInternal.PersistentSpaceManager` (`connectionID`, `spaceID`, `registeredWindows`)
   * `SpotlightUIInternal.LockscreenSpaceManager` (`connectionID`, `spaceID`, `isLocked`, `isShieldUp`, `shieldRaisedToken`, `shieldLoweredToken`)

**Reference macOS `CGWindowLevelForKey` values observed on this host:**
* `kCGNormalWindowLevelKey` (`0`), `kCGFloatingWindowLevelKey` (`3`), `kCGModalPanelWindowLevelKey` (`8`), `kCGUtilityWindowLevelKey` (`19`), `kCGDockWindowLevelKey` (`20`), `kCGMainMenuWindowLevelKey` (`24`), `kCGStatusWindowLevelKey` (`25`), `kCGPopUpMenuWindowLevelKey` (`101`), `kCGOverlayWindowLevelKey` (`102`), `kCGHelpWindowLevelKey` (`200`), `kCGDraggingWindowLevelKey` (`500`), `kCGScreenSaverWindowLevelKey` (`1000`), `kCGAssistiveTechHighWindowLevelKey` (`1500`).

### 3.4 Live `Siri AI.app` Window Observations (`CGWindowListCopyWindowInfo`)
While idle (not invoked), `Siri AI.app` (PID `706`) keeps two windows resident in WindowServer:
* **Window `20` (Main Floating HUD)**:
  * `kCGWindowLayer = 23` (identical layer to `Notification Center` window `32`, sitting directly below `kCGMainMenuWindowLevelKey = 24`)
  * `kCGWindowBounds = { X = 475, Y = 87, Width = 520, Height = 377 }` (horizontally centered on the `1470px` display: `(1470 - 520) / 2 = 475`, below the menu bar)
  * `kCGWindowAlpha = 0` (pre-warmed and hidden via alpha rather than destroyed, enabling zero-latency presentation)
* **Window `67` (Auxiliary Pre-warm Surface)**:
  * `kCGWindowLayer = 0`, `kCGWindowBounds = { X = 0, Y = 456, Width = 64, Height = 64 }`, `kCGWindowAlpha = 1`

### 3.5 Modern `SpotlightUIInternal.FluidWindow` Behavior
`CampoUIInternal.MacWindowManager` (subclass of `SpotlightUIInternal.WindowManager`) owns a `SpotlightUIInternal.FluidWindow : SPUIControllerEnabledPanel : NSPanel`:
* **Window State Machine** (`CampoUIInternal`):
  * `AssistantFieldWindowState` (floating Type-to-Siri prompt pill)
  * `AssistantMenuWindowState` (menu/corner floating assistant panel)
  * `InlineThinkingWindowState` (compact thinking/latency indicator)
  * `SingleChatWindowState` / `CampoCanvasWindowState` / `FullAppWindowState` (expanded/full-window chat)
* **Dynamic Hit-Testing (`eventShapeRegions`)**: `FluidWindow` tracks `eventShapeRegions` and builds `currentEventShapePath` (`_createEventShapePath`) so regions outside the active pill/card pass pointer events through while active UI captures clicks.
* **Custom Dragging**: `FluidWindowDragGestureRecognizer : NSPanGestureRecognizer` handles mouse and touch drag phases (`onInputBegan`, `onDragBegan`, `onDragMoved`, `onDragEnded`) via `performWindowDragWithEvent:` and `WindowSizing` (`constrain(frame:to:for:)`).

---

## 4. Complete Inventory of UI Elements Inside Siri

### 4.1 Legacy / Classic Siri UI (`SiriUI.framework` + `SiriSharedUI.framework`)
1. **Root View (`SiriUISiriView`)** — decoded initial NIB size `{120, 84}` (`OiY-0m-Dyx-view-8tt-cS-Wha.nib`):
   * `statusView` (`SiriUISiriStatusView`) — docked input/orb bar
   * `remoteContentView` (`NSView`) — scrollable transcript & snippet cards container
   * `reportBugButton` (`SiriUIButton`) — revealed on hover via `NSTrackingArea`
2. **Status / Input Bar (`SiriUISiriStatusView`)**:
   * **Orb (`SiriUIOrbView : SUICOrbView`)** + `SiriUITalkGestureTarget` + `NSPressGestureRecognizer`: audio-reactive animated orb driven by `audioInputPowerLevelDidUpdate:` / `audioOutputPowerLevelDidUpdate:` and `AVQueuePlayer`/`AVPlayerLooper`.
   * **Type-to-Siri Field (`SiriUITextInputField : NSSearchField`)**: default height `40pt` (`SiriUIDefaultTextFieldHeight`), custom `SiriUITextInputFieldCell` + `SiriUITextInputView` (`NSTextView`), query history navigation (`Up`/`Down`/`Return`/`Tab`), plus `SiriSharedUIAttachmentsButton`, `SiriSharedUIAttachmentsMenuView`, and `SiriSharedUIAttachmentsPreviewHostingContainer`.
   * **Buttons & Indicators**: `SiriUICloseButtonView` (`SiriUICloseButtonPadding = 16pt`), `SiriUITalkToSiriButtonView`, `SiriUISiriIconToggleButtonView`, `SiriUIReportConcernButtonView`, `SiriSharedUISpinningActivityIndicator`, and `SiriUIRequestHandlingStatusView` (ASR & execution status labels).
   * **Backdrop (`SiriSharedUINotificationCenterPlatterView` / `SiriSharedUIStandardVisualEffectView`)**: `NSVisualEffectView` platter.
3. **Cards & Snippets (`SiriUICard`, `SiriUICardView`, `SiriUICardHeaderViewController`, `SiriUISnippetContainerView`, `SiriUIHostingView`)**:
   * **Header/Sash**: app icon (`NSImageView`), summary title (`SiriUIContentLabel`), optional back button (`backNavigationButton`), and **stash/pin button** (`SiriUIStashButton`) + drag-out image (`dragOutImage`) for pinning cards into Notification Center.
   * **Body & Footers**: `SiriUICardSnippetView` / `SiriUIHostingView` (SwiftUI `VRXVisualResponse`), `SiriUISuggestionsView`, `SiriUITwoButtonFooterView`, `SiriUIActionableFooterView`.
4. **Auto-Dismissal (`SiriUIAutoDismissalController`)**:
   * Combines hover state (`NSTrackingArea`), `isKeyWindow`, inactivity timer, Space-change detection (`_spaceChanged`), Spotlight detection (`_maybeSpotlightIsUp`), and click-outside event monitors (`_dismissalEventMonitor`) with hold-back grace timers (`_clickOutsideOfContentHoldBackTimer`).

### 4.2 Modern Apple Intelligence / Campo Siri UI (`CampoUIInternal` + `SiriSharedUI` + `SiriUICore`)
1. **Screen Edge Light (`SiriUIEdgeLightWindow : NSWindow` + `SUICEdgeLightMaskMetalLayer : CAMetalLayer`)**:
   * Separate full-screen, click-through (`ignoresMouseEvents`), non-accepting (`acceptsFirstResponder = NO`) Metal window.
   * Driven by `CADisplayLink` + `SUICWEdgeLight` + `default.metallib` shaders with spring physics (`flameSpring`, `onSpring`, `volumeSpring`, `glowSpring`, `noiseSpeedReducerSpring`, `energySpring`, `lightnessSpring`), 11 light sources (`lights[11]`), `updateVolumeInputdB:`, `setInputAveragePowerLevel:withPeakPowerLevel:`, and `dismissalBlur:` (`CAFilter`).
2. **SAE Container & Droplet Morphing (`SiriSharedUISystemAssistantExperienceContainerView` + `SiriSharedUIDropletContainerView`)**:
   * Independent droplet containers that merge/split ("mitosis" animations) across states: `textFieldView`, `resultView`, `voiceLoadingView`, `textFieldLoadingView`, `collapseLoadingView`, `continuerPill`, `bottomFloatingButtonView`, `suggestionsDropletView`, `snippetsDropletView`.
   * Uses `SiriSharedUIStandardViewDropletMaterial` (Liquid Glass / `_Glass` with light/dark Fresnel alpha, inner/outer glow radii, shimmer `SiriSharedUIStreamingLightView`, and `SiriSharedUIPlatterGlowView`).
3. **Prompt Pill (`CampoUIInternal.PromptField`, `PromptFieldChrome`, `AssistantPromptField`)**:
   * Liquid Glass container (`resolvedGlass`, `resolvedMaterial`), leading/trailing accessory slots (attachments menu, photo/file attach, voice mode button `VoiceModeButtonViewModel`), `PromptReturnKeyBehavior`, and `SuggestionChatInputView`.
4. **Smart Dialog & Streaming Response (`SiriSharedUISmartDialogView`, `CampoMarkdown`)**:
   * Houses `SiriSharedUILatencyView` (latency pill), `SiriSharedUICompactUserUtteranceView` (live speech echo), `InlineThinkingViewModel`, streaming markdown response, `SiriSharedUIAttributionListContainer`, and `BaseCardView` / `CardBadgeView`.
5. **Follow-up Suggestions (`TextSuggestionsView`, `TextSuggestionsContentView`)**:
   * Staggered spring-animated chips (`suggestionsViewStaggerDelay`) that merge into a loading pill on tap (`pillMergeContinuerWithIndex:` → `postPillMergeBounce`).
6. **Mac Assistant Island (`MacAssistantIslandCoordinator`, `MacAssistantIslandSessionModel`, `AssistantIslandClient`)**:
   * Coordinates top-center compact island (`IslandState.SiriState`, `IslandAnchorTransition`, `SiriWaveAudioModel`) and `CALayer` portal IDs (`contextId`, `renderId`) across processes via `FBSScene`.

---

## 5. Exact Observed Constants & Visual Recipe

Measured directly via `dlsym` on `SiriUI.framework` and `SiriSharedUI.framework`, and `plutil` on `fullScreenBannerBackground.materialrecipe`:

| Constant / Parameter | Value | Role |
|---|---|---|
| `SiriUIDefaultTextFieldHeight` | `40` pt | Default Type-to-Siri prompt input height |
| `SiriUICloseButtonPadding` | `16` pt | Close button inset |
| `SiriUISAEFixedPositionBottomPadding` | `16` pt | Bottom anchor padding in fixed position |
| `SiriUISAEWindowMaxHeight` | `5000` pt | Upper bound for dynamic container sizing |
| `SiriSharedUISAEContentMaxWidthPadRegular` | `425` pt | Compact content max width |
| `SiriSharedUISAEContentMaxWidthPadLarge` | `500` pt | Expanded content max width (`Siri AI` window 20 = `520` px) |
| `SiriSharedUISAEContainerSpring` | damping `0.825`, response `0.62832` | Main container show/morph spring |
| `SiriSharedUISAEContainerHeightChangeSpring` | damping `0.7`, response `0.4` | Dynamic height expansion/collapse spring |
| `SiriSharedUISAEContainerPillMergeSpring` | damping `0.65`, response `0.35` | Pill-to-card merge spring |
| `SiriSharedUISAEContainerPostPillMergeSpring` | damping `0.825`, response `0.4` | Post-merge settle spring |
| `SiriSharedUISAEDrilledInHeaderSpring` | damping `0.75`, response `0.62832` | Card drill-in header transition |
| `SiriSharedUISAELatencyPillSpring` | damping `0.6`, response `0.6` | Latency/thinking pill spring |
| `SiriSharedUISAEGlassMaterialAnimationDuration` | `0.5` s | Glass backdrop fade/transition duration |
| `SiriSharedUISAEContainerLineAnimationDelay` | `0.03` s | Stagger delay between animated lines/chips |
| `fullScreenBannerBackground` material | `backdropScale = 0.25`, `blurRadius = 30`, `zoom = 0.05`, `tintAlpha = 0.25`, `tintColor = black` | Dark tinted frosted glass recipe |

---

## 6. NEXUS Gap Analysis & macOS Implementation Blueprint

### 6.1 What NEXUS Currently Does on macOS (and Why It Falls Short)
Inspection of `macos/src-tauri/src/` shows:
* **Good foundation already present**:
  * `macos/src-tauri/Info.plist` sets `LSUIElement = true`, and `lib.rs` sets `app.set_activation_policy(tauri::ActivationPolicy::Accessory)`.
  * `macos/src-tauri/Cargo.toml` already includes `objc2 = "0.6"` and `window-vibrancy = "0.8"`.
  * `macos/src-tauri/src/agent_island.rs` already uses a pre-sized top-center overlay window with `set_ignore_cursor_events` outside the drawn pill/panel bounds.
* **The exact gap**:
  * `dyn_windows.rs` (`get_or_create_window`) only calls Tauri's `.always_on_top(true)` and `apply_vibrancy(..., NSVisualEffectMaterial::Sidebar, ...)`.
  * `stage.rs` (`stage_show_sync`) has a `#[cfg(target_os = "windows")]` `SetWindowPos(HWND_TOPMOST)` block, **with no `#[cfg(target_os = "macos")]` counterpart**.
  * `commands.rs` (`open_settings_window`, `set_sidebar_depth`) only calls `win.set_always_on_top(...)`.
  * On macOS, Tauri/`tao`'s `.always_on_top(true)` merely sets `NSWindow.level = NSFloatingWindowLevel` (`3`) on a standard `NSWindow`:
    1. It **sits below full-screen apps, menus, Notification Center (`23`), and Spotlight/Siri (`23`)**.
    2. It **does not join all Spaces or mark itself `FullScreenAuxiliary`**, so full-screen apps hide it or cause Space switches.
    3. Focusing a standard `NSWindow` (instead of a non-activating `NSPanel`) can interfere with the user's active window/Space.
  * `dyn_windows.rs` destroys windows on close (`destroy_window`), whereas `Siri AI.app` keeps its floating HUD resident at `alpha = 0` for instant zero-frame invocation (important on macOS where `WKWebView` is lighter than Windows `WebView2`, or for a dedicated lightweight HUD).

### 6.2 Concrete Implementation Plan for NEXUS (macOS-First)

1. **Create a shared `macos_panel.rs` helper in `macos/src-tauri/src/` (using `objc2`, already in `Cargo.toml`)**:
   * For every floating NEXUS window (`stage`, `agent-island`, `sidebar`, `calibrate-toolbar`, and a new Siri-style `assistant-hud` pill/card):
     * **Window Level**: Set `NSWindow.setLevel:` to **`23`** (matching `Siri AI` / Notification Center, right under the menu bar) for interactive HUD/sidebar windows, and **`25`** (`NSStatusWindowLevel`) or **`1000`** (`NSScreenSaverWindowLevel`) for the click-through `stage` / edge-light canvas so it renders above full-screen video and apps.
     * **Collection Behavior**: Set `NSWindow.setCollectionBehavior:` to:
       ```text
       NSWindowCollectionBehaviorCanJoinAllSpaces (1 << 0)
       | NSWindowCollectionBehaviorTransient (1 << 3)
       | NSWindowCollectionBehaviorIgnoresCycle (1 << 6)
       | NSWindowCollectionBehaviorFullScreenAuxiliary (1 << 8)
       ```
       (`CanJoinAllSpaces | FullScreenAuxiliary` is mandatory so the window appears **above full-screen apps** on every Space without forcing a Space transition.)
     * **Non-Activating Panel & Transparency**:
       * Either subclass/convert to `NSPanel` with `NSWindowStyleMaskNonactivatingPanel` (`1 << 7`) + `setFloatingPanel(true)` (e.g., via `objc2` or `tauri-nspanel`), or at minimum set `setHidesOnDeactivate(false)`, `setOpaque(false)`, `setBackgroundColor(NSColor::clearColor())`, `setHasShadow(false)` (letting CSS render the shadow cleanly without rectangular AppKit shadow artifacts during spring resize).
       * Allow key focus **only when typing** (`canBecomeKeyWindow = true` when the Type-to-NEXUS input is focused; `set_focusable(false)` / non-activating during voice-only or passive hover states).
     * **Re-assert on `show()` and Space/Display changes**: Hook `NSWorkspaceActiveSpaceDidChangeNotification` and `stage_show_sync` so level & collectionBehavior never drift after hide/show or wake-from-sleep.

2. **Unify NEXUS Floating UX Around Siri's Proven Patterns**:
   * **Pre-warmed Persistent Floating Pill/Card (`520px` max width)**: Follow `Siri AI.app` window `20` and `agent_island.rs` — keep one transparent panel resident at `alpha = 0` (or `hide()`/`orderOut:` with instant `alpha = 1` fade) and morph inside the view using Siri's spring curves (`0.628s` / `0.4s`) instead of resizing the OS window on every state change.
   * **Optional Full-Screen Click-Through Edge-Light Mode**: Reuse `stage` (at level `25`/`1000`, `ignoresMouseEvents = true`, `CanJoinAllSpaces | FullScreenAuxiliary`) to render a lightweight CSS/WebGL inner-edge glow synced to mic/TTS power levels (mirroring `SiriUIEdgeLightWindow` + `SUICEdgeLightMaskMetalLayer`) when voice is active, without blocking a single pixel of user input.
   * **Glass & Vibrancy**: On macOS, switch `window_vibrancy` from `NSVisualEffectMaterial::Sidebar` to `NSVisualEffectMaterial::HudWindow` or `Popover` (`NSVisualEffectState::Active`, `cornerRadius = 20–24`) paired with Siri's dark tint (`tintAlpha ~ 0.25`, `blurRadius ~ 30`).
   * **Auto-Dismissal & Click-Outside Discipline**: Mirror `SiriUIAutoDismissalController` — pause auto-dismiss while hovering (`mouseEntered`/`mouseExited`) or typing (`isKeyWindow`), and dismiss cleanly on `Escape` or outside click once idle.

3. **Windows Parity Note (Future Cross-Platform Alignment)**:
   * On Windows (`WINDOWS/src-tauri/`), the equivalent behavior is already partially covered via `HWND_TOPMOST` + `WS_EX_TOOLWINDOW` + `WS_EX_NOACTIVATE` (`agent_island.rs`, `stage.rs`, `dyn_windows.rs`) and `dwm_corners.rs` / `sidebar_backdrop.rs`; keeping the shared `WindowState` / spring constants (`520px` max width, `40px` input height, `0.4s` height spring, `alpha`/CSS morphing without OS-window resize) ensures both macOS and Windows share one frontend HUD choreography while each OS uses its native floating-panel backend.
