---
title: Compatible formats
nav: Compatible formats
description: Formats that can be installed without changes - Gopeed extensions and .user.js userscripts.
---
# Compatible formats

Besides its own plug-in format, Indium can directly install the two formats below. The app converts them into plug-ins during installation. The original programs do not have to be changed.

| Files | Installed as |
|---|---|
| A folder with `manifest.json` | [Gopeed extension](#gopeed-extensions) |
| [`.user.js`](#userjs) | [Attached script](scripts.md#attached-scripts) |

[Publishing Gopeed extensions and userscripts of others](publish.md#publishing-gopeed-extensions-and-userscripts-of-others) describes how the work of others is added to a plug-in directory.

## Gopeed extensions

A folder with Gopeed's `manifest.json` can be installed.

### Supported API

| Area | What is supported |
|---|---|
| Events | `onResolve`, `onStart`, `onError`, `onDone` |
| Runtime | `gopeed.runtime.webview`, `runtime.blob`, `runtime.ffmpeg` |
| Requests | Proxies, `skipVerifyCert`, `__gopeed_setFingerprint` |
| Other | Settings and storage |

### Differences

- The environment is [QuickJS](js.md), without modules of Node.
- `onResolve` is called at the same time as [`onAdd`](engine.md#engineonadd), before the user taps "Download". If the user creates the task without waiting for the list of files, it is called after the task has started. All resolved files belong to one task.
- `runtime.ffmpeg` does not support chapters, and `supportsChapters` is `false`.
- `ftp:` is not supported. ed2k and BitTorrent are only supported in the full edition.

### `plugin.json`

A `plugin.json` beside `manifest.json` can limit permissions and add translations. It is optional. Without it, the extension can connect to any host.

| Property | Description |
|---|---|
| `compat` | Always `"gopeed@2"` |
| `version` | Must be the version in `manifest.json` |
| `permissions` | The permissions of the whole extension, at the top level. Only `network` and `web.navigate` are supported |
| `language`, `locales` | Translations. Each language has the format of a [language file](locales.md#language-files) |

```json
{
  "id": "my-extension",
  "name": "My Extension",
  "version": "1.0.0",
  "compat": "gopeed@2",
  "permissions": { "network": ["api.example.com"] },
  "language": "en",
  "locales": { "zh-Hant": { "name": "我的擴充" } }
}
```

## `.user.js`

`.user.js` is the format of scripts for browser extensions such as Tampermonkey. Indium installs them as [attached scripts](scripts.md#attached-scripts).

### Headers

These headers are supported:

| Header | Purpose |
|---|---|
| `@match`, `@include`, `@exclude`, `@exclude-match` | The pages on which the script runs |
| `@run-at`, `@noframes`, `@inject-into`, `@sandbox`, `@unwrap` | How the script runs |
| `@connect` | The hosts to which it can connect |
| `@require`, `@resource` | Other files that it uses |
| `@icon`, and headers with a language such as `@name:ja` | The icon and translations |

`@run-in` is not supported.

### Functions

Both `GM_*` and `GM.*` are supported, but `log` only exists as `GM_log`. For `addValueChangeListener` and `removeValueChangeListener`, `@grant` must contain the name that begins with `GM_`.

| Area | Functions |
|---|---|
| Data | `getValue`, `setValue`, `deleteValue`, `listValues`, `getValues`, `setValues`, `deleteValues`, `addValueChangeListener`, `removeValueChangeListener` |
| Connections | `xmlhttpRequest`, `download`, `cookie` |
| Page | `addStyle`, `addElement`, `getResourceText`, `getResourceURL`, `unsafeWindow` |
| Interface | `registerMenuCommand`, `unregisterMenuCommand`, `notification`, `setClipboard`, `openInTab`, `audio` |
| Tabs | `getTab`, `saveTab`, `getTabs`, `window.close`, `window.focus`, `window.onurlchange` |
| Other | `info`, `log` |

`GM_info.scriptHandler` is `Indium`. `GM_webRequest` is not supported. If a script uses functions that are not supported, the plug-in's settings page lists them.
