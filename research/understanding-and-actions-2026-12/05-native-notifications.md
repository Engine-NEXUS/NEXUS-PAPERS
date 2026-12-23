# 05. Native notifications

## 1. Linux: a clear standard with many options

Desktop Notifications Specification 1.3 **[D]** ([text](https://specifications.freedesktop.org/notification/latest-single/)):

- `Notify(app_name, replaces_id, app_icon, summary, body, actions, hints, expire_timeout)` returns a number.
- `replaces_id`: the server must replace the old one "atomically (ie with no flicker or other visual cues)".
- `actions`: pairs of key and label. The key `default` is the click on the message itself.
- `expire_timeout`: −1 the server decides, 0 never.
- Urgency 0, 1, 2. "Critical notifications **should not** automatically expire": a recommendation.
- `ActionInvoked`: "Clients should not assume the server will generate this signal."
- `GetCapabilities`: action-icons, actions, body, body-hyperlinks, body-images, body-markup, icon-multi, icon-static, persistence, sound.
- `ActivationToken` can come before the click. On Wayland a window may come to the front only with such a token, so it must be handed on.

**Meaning.** Ask once at the start. No `actions` → the text must say how to open the panel ("say: show the alert"). No `persistence` → NEXUS's
history is the only memory. No `body-markup` → plain text; always escape, because names of branches may contain `<`.

## 2. Windows

- The state of the shell (full screen, presentation, quiet time) can be read with `SHQueryUserNotificationState` **[D]**
  ([states](https://learn.microsoft.com/en-us/windows/win32/api/shellapi/ne-shellapi-query_user_notification_state)). NEXUS does so to choose between its own box and
  the native one. With only the native way this choice disappears: Windows decides.
- For clicks after the program has ended, Microsoft's older pages describe a COM activator, registered with a shortcut in the Start menu **[S]**
  ([activation](https://learn.microsoft.com/en-us/windows/uwp/design/shell/tiles-and-notifications/toast-desktop-apps)). Pages disagree whether apps without a package
  need the shortcut. NEXUS shows notifications with a registry entry alone **[C]**; the comment in the code says that this has not been verified
  on a device.
- The name of the app (AUMID) should be at most 129 characters **[S]**.
- The page about other kinds of unpackaged apps returned 404 on the day of the research. Nothing here relies on it.

Two ways for old entries: build the activator, or remove NEXUS's entries when it closes. The second is smaller, but the owner then loses the
list overnight. Proposal: an address of NEXUS's own (`nexus://notify/open?...`, exists) as activation for entries, so that Windows
starts the program. The code avoids this today on purpose, because an old installed copy might start. First make sure that only one copy
registers the address.

## 3. macOS

- Permission must be requested if messages, sounds or badges are used, and the person can refuse **[S]**
  ([UNUserNotificationCenter](https://developer.apple.com/documentation/usernotifications/unusernotificationcenter.md)).
- Buttons are defined in categories that are registered at the start **[S]**
  ([categories](https://developer.apple.com/documentation/usernotifications/declaring-your-actionable-notification-types.md)).
- The app must be signed for the question to appear, also in development. This comes from Microsoft's guide for .NET on Apple systems **[S]**
  ([guide](https://learn.microsoft.com/en-us/dotnet/ios/app-fundamentals/user-notifications)); Apple's own page could not be read (it returned only its title).
- A developer reports that background programs outside the app cannot send them **[O]** ([forum](https://developer.apple.com/forums/thread/804854)).
- Rust bindings: `objc2-user-notifications` ([crate](https://docs.rs/objc2-user-notifications/0.2.0/index.html)). Not examined.

## 4. Libraries

| | Windows | macOS | Linux | Notes |
|---|---|---|---|---|
| [Tauri plugin](https://v2.tauri.app/plugin/notification) | installed apps only **[D]** | yes | yes | Page (2026-12-21): actions are "only available on mobile platforms". [Change list](https://v2.tauri.app/release/notification/all-versions/) 2.6.0 (2026-10-10): clicks and buttons on desktop reach `onAction`. **They contradict each other.** The page asks for Rust 1.94 |
| [notify-rust](https://docs.rs/notify-rust/latest/notify_rust/) 4.19.1 | shows; no buttons, no replacing **[D]** | with UserNotifications: buttons, replacing | complete | Licence not on that page; check before use |
| [tauri-plugin-notifications](https://raw.githubusercontent.com/Choochmeque/tauri-plugin-notifications/main/README.md) | buttons and input, own backend | notification centre | through notify-rust | MIT; by one person; clicks after exit not described |

Recommendation: keep the finished Windows code, use `zbus` (already a dependency) on Linux, Apple's interface on macOS. Reason: the common part is
small, and what differs is exactly what the libraries leave out.

## 5. Which events deserve one?

A message for something the owner is already looking at is noise. Order of questions:

1. Is the panel about it open? → history only.
2. Muted? → history only.
3. Does it need the owner? → native, urgent if it failed.
4. Otherwise → native, quiet.

The same subject replaces its older message.
