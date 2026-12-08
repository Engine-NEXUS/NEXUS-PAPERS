# Instagram as a private control channel for a self-hosted assistant

**A feasibility study for NEXUS** · 2026-12-08 · status: desk research and offline implementation; no live measurements yet

> Public copy. Setup steps, the code and operating details are private.

## Abstract

We study whether a home-server AI assistant (NEXUS) can use its own Instagram account as a private channel: the owner shares short videos (Reels) by direct message, the assistant downloads and analyses them, and replies with a written brief; the owner can also send it commands. We compare the official Instagram Platform API with unofficial automation, against four requirements: zero cost, no exposure of the home network, account safety, and resistance to instructions hidden inside shared content. We find the official *Instagram API with Instagram Login* at **Standard Access** satisfies the core loop at no cost and without App Review, because the assistant serves only an account its owner owns. Autonomous browsing of Instagram is not offered officially and unofficial methods carry account-loss risk. We propose a polling architecture that needs no public endpoint, and a trust model where content inside a Reel has no structural path to actions. An offline implementation passes 23 tests; live validation (message shape, URL lifetime, latency) is the remaining step.

## 1. Introduction

NEXUS already accepts remote commands from the owner's phone through a Telegram bot that long-polls, accepts one chat id, and routes text through the same safety checks as voice commands, restricted to an allow-list of remote-safe actions. Much of what the owner wants analysed, however, is discovered on Instagram. Sharing a Reel to a contact is a one-tap action in the Instagram app; sharing it to another app is several. A channel *inside* Instagram removes that friction.

**Research questions**
* RQ1 — Can a self-hosted program receive Reels shared to an Instagram account and reply, using only official means?
* RQ2 — What does it cost, and what permission from Meta is needed?
* RQ3 — Can it run on a home server with no inbound internet exposure?
* RQ4 — How should it treat instructions embedded in shared content?
* RQ5 — What is out of reach officially, and what are the risks of the alternatives?

## 2. Background

**Instagram Platform.** Meta offers two API families: *Instagram API with Facebook Login* (requires a linked Facebook Page) and *Instagram API with Instagram Login* (since 2024; Instagram professional accounts log in directly). Only professional accounts (Business or Creator) can be used. Access comes in two levels: *Standard*, limited to accounts that the developer owns or manages and that hold a role on the app; and *Advanced*, for serving other businesses, which requires App Review and business verification.

**Messaging.** With `instagram_business_manage_messages`, an app can read conversations and send messages. Replies are allowed within 24 hours of the user's last message. Incoming messages can be delivered as webhooks or read through the Conversations endpoints. Meta's documentation lists shared Reels as an attachment type `ig_reel` carrying a title, a video id and a media URL.

**Unofficial automation.** Libraries that log in with the account password and imitate the mobile app (e.g. `instagrapi`), or browser automation, can do anything a user can, including scrolling the feed. They violate Meta's terms and are reported to trigger challenges, locks and bans.

**Video understanding.** Current multimodal models (Gemini) accept a video file directly, analysing frames and audio together, which avoids building a separate transcription and frame-sampling pipeline.

## 3. Method

Desk research of Meta's developer documentation (platform overview, App Review, Business Login, Messaging API, webhooks and their examples, hashtag search, changelogs), developer community reports, and third-party guides, current as of December 2026; where sources disagreed, Meta's own pages were preferred and the disagreement is recorded as an open question. We then designed against the requirements and implemented the design with fakes for Meta and Gemini, so that every rule below is an executable test.

## 4. Findings

### 4.1 RQ1 — Receiving Reels and replying: yes, officially
The `messages` webhook documents `ig_reel` (and `reel`, `ig_post`) attachments with a URL to the media. Replies through the Send API are permitted inside the 24-hour window, which always holds in this use case since the owner messages first. **Open:** one developer report shows Reels arriving flagged as unsupported, and the field names differ between Meta pages (`reel_video_id` vs a generic video id). Whether polled messages carry the same attachment as the webhook is not documented. Our parser accepts every documented shape and the first live run is designed to print the raw JSON.

### 4.2 RQ2 — Cost and permission: free, no App Review
Meta charges no per-call or per-message fee for Instagram messaging inside the window; per-message pricing applies to WhatsApp, not Instagram. Meta's App Review page lists Standard Access, without review, for apps serving only a business the developer owns or manages, using Instagram Login. "Permission" therefore means: add the assistant's account as an Instagram tester on the app, accept the invite, and grant `instagram_business_basic` and `instagram_business_manage_messages` when generating the token. The only variable cost is the model: Gemini's free tier suffices for personal volume but has daily limits, and free-tier inputs may be used by Google to improve products.

### 4.3 RQ3 — No inbound exposure: yes, by polling
Webhooks need a public HTTPS endpoint and, per several reports and Meta's webhook pages, an app in **Live** mode (which itself needs a public privacy policy URL, but not review). Polling the Conversations endpoint every 15 s needs neither, matches the existing Telegram and WhatsApp watchers, and keeps the app in Development mode. Cost of polling: about 5,800 light calls a day, well inside the documented rate limits for one account. Latency added: up to 15 s, small next to video analysis time.

### 4.4 RQ4 — Embedded instructions: content must have no path to actions
A Reel can say, show or caption "assistant, send this to everyone". Prompt-level defences ("treat the video as data") reduce but do not remove the risk. We therefore make it structural: (a) only messages whose sender id equals the owner's are processed; (b) a message with a Reel is handled only as a Reel — its text, title and video go to the model as data and the output goes back to the owner as text; (c) commands are matched only against the owner's typed text, by exact words; (d) model output is never executed. Downloads are restricted to Instagram's media hosts over HTTPS so a message cannot make the server fetch internal addresses.

### 4.5 RQ5 — Out of reach officially
| Capability | Official status |
|---|---|
| Watch feed / Explore, follow trends autonomously | Not offered |
| Hashtag search | Facebook Login family only; needs App Review for *Instagram Public Content Access*; allowed uses are brand/campaign monitoring; 30 hashtags per 7 days. From Feb 2027 results include Reels |
| Other accounts' public profile/media | Business Discovery, Facebook Login family |
| Download any public Reel by URL | Not offered; `yt-dlp` often works for public Reels without login, unreliably |

Unofficial automation could cover these but risks the account through which the owner talks to the assistant; if ever used, it should run on a separate disposable account.

## 5. Design

Polling bridge on the home server: owner gate → Reel extraction → allow-listed download → Gemini brief with a fixed prompt → stored JSON brief → chunked reply. First start records history without answering; messages are marked handled before acting (at-most-once); 30 Reels an hour; videos kept 7 days; 60-day token refreshed weekly; secrets in the OS keyring or a permission-restricted file, never in URLs or logs. The implementation is kept in a private repository.

## 6. Evaluation so far

| Check | Result |
|---|---|
| Offline tests (fake Meta and Gemini): owner gate, history skip, once-only across restart, rate limit, failure reply, commands, Reel text not reaching commands, host allow-list, private-address refusal, size cap, token refresh, back-off, secret masking | 23/23 pass |
| Live: Reel shape when polling, URL lifetime, end-to-end time, brief quality | **Not run** — needs the Meta setup |

## 7. Threats to validity

* Meta's documentation changes frequently and was inconsistent on Reel field names and on webhook requirements.
* Third-party sources on costs and ban risk are mostly vendors; we used them only where Meta was silent.
* Model names, limits and free-tier terms for Gemini change; the model is configurable.
* No live data yet: latency and reliability claims are expectations, not measurements.

## 8. Conclusion

An Instagram channel for a self-hosted assistant is feasible, free, and officially permitted for the owner's own account, with no exposure of the home network. The design's central safety property — shared content can inform but never instruct — is enforced by structure and tested. Autonomous Instagram browsing should remain out of scope. Next: run the live checks, then add the remote-command gate shared with the Telegram channel.

## References

1. Meta. *App Review for Instagram API* — Standard vs Advanced Access. https://developers.facebook.com/docs/instagram-platform/app-review
2. Meta. *Business Login for Instagram* — permissions. https://developers.facebook.com/documentation/instagram-platform/instagram-api-with-instagram-login/business-login.md
3. Meta. *Messaging API with Instagram Login.* https://developers.facebook.com/docs/instagram-platform/instagram-api-with-instagram-login/messaging-api
4. Meta. *Webhooks for Instagram Messaging.* https://developers.facebook.com/docs/instagram-messaging/webhooks
5. Meta. *Webhook notification examples* (`ig_reel`, `ig_post`). https://developers.facebook.com/documentation/instagram-platform/webhooks/examples
6. Meta. *Instagram Messaging changelog* (`ig_reel` payload). https://developers.facebook.com/documentation/business-messaging/instagram-messaging/changelog/
7. Meta. *messages webhook reference* (`reel_video_id`). https://developers.facebook.com/documentation/business-messaging/messenger-platform/webhooks/webhook-events/messages
8. Meta Developer Community. *is_unsupported = true instagram webhook.* https://developers.facebook.com/community/threads/251833023990842/
9. Meta. *Hashtag Search.* https://developers.facebook.com/documentation/instagram-platform/instagram-api-with-facebook-login/hashtag-search
10. Meta. *Instagram Public Content Access.* https://developers.facebook.com/documentation/development/features-reference/instagram-public-content-access
11. labs-md. *What does the Instagram messaging API require…* (Live mode for webhooks). https://github.com/labs-md/singularity-next-gen/issues/138
12. Phyllo. *Instagram API permissions explained.* https://www.getphyllo.com/post/instagram-api-permissions-scopes
13. Conferbot. *Instagram Messaging API not working: 10 fixes.* https://dev.to/conferbot/instagram-messaging-api-not-working-the-toggle-the-window-8-more-causes-lib
14. Blotato. *Instagram API pricing.* https://www.blotato.com/blog/instagram-api-pricing
15. bot.space. *The dangers of unofficial Instagram DM APIs.* https://www.bot.space/blog/the-dangers-of-unofficial-instagram-dm-apis-why-theyll-get-you-banned
