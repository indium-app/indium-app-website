---
title: Page scripts
nav: Page scripts
description: JavaScript that runs inside web pages and can read and change their content.
---
# Page scripts

A page script is JavaScript that a plug-in places into web pages. It can read and change the content of a page and send data to the UI. Typical uses are finding content that can be downloaded and adjusting how a page looks.

| Item | Content |
|---|---|
| Declaration | [`operation.scripts`](manifest.md#operation) |
| Permission | [`web`](permissions.md#web) |

```json
"operation": {
  "scripts": [ { "matches": ["https://*.photos.example/*"], "file": "count.js", "runAt": "end" } ]
}
```

- Scripts run in the plug-in's own [browser](browser.md) and in its [pages with a URL](manifest.md#page). To run in the browsers of other plug-ins, use [attached scripts](#attached-scripts).
- A script can access the content of the page but cannot see the variables of the page's programs. To run in the same environment, declare `web.script: "page"`.
- Scripts have no `indium`. They send data to the UI with `host.post()`.
- Existing `.user.js` scripts can be installed as they are, see [Compatible formats](compat.md#userjs).

## `PageScript`

A `PageScript` is an item of `operation.scripts`. It states on which pages and at what time a script runs.

| Property | Type | Default | Description |
|---|---|---|---|
| `matches` | `string[]` | | The pages on which the script runs, as [URL patterns](manifest.md#url-patterns). If the path contains `?`, the part after `?` is compared as well |
| `file` | `string` | | A JavaScript file in the plug-in |
| `runAt` | `'start' \| 'end' \| 'menu'` | `'start'` | When the script runs: `start` is before the programs of the page, `end` is after the content has loaded, and `menu` is when the user chooses it from the menu (attached scripts only) |
| `frames` | `'main' \| 'all'` | `'main'` | Where the script runs. `all` includes iframes |
| `includes` | `string[]?` | | More pages on which the script runs. The entries use wildcards or have the form `/regular expression/`, and are compared with the whole URL |
| `excludes` | `string[]?` | | Pages on which the script does not run, in the format of `includes` |
| `excludeMatches` | `string[]?` | | Pages on which the script does not run, in the format of `matches` |
| `requires` | `string[]?` | | Files that run before the script |

## `host.post()`

```ts
host.post(data: any): void
```

Sends data to the UI, which receives the event [`message`](browser.md#message). The data must be convertible to JSON and can be up to 1 MB.

This function only exists in the own scripts of plug-ins that declare `operation.entry`. Attached scripts do not have it.

## Attached scripts

An attached script is a plug-in whose `type` is `script`. It has no pages of its own and runs in browsers that allow it:

```json
{
  "id": "wide-video",
  "name": "Wide Video",
  "version": "1.0.0",
  "type": "script",
  "operation": {
    "env": "web",
    "scripts": [ { "matches": ["https://video.example/*"], "file": "wide.js", "runAt": "end" } ]
  }
}
```

The plug-in with the browser decides with [`browser.attach`](manifest.md#browser) which attached scripts it allows. The value is `"*"` or a list. In a list, `source/id` stands for one plug-in and `source/*` for all plug-ins of that source.

| Property | Description |
|---|---|
| `auto` | The scripts run automatically |
| `manual` | The scripts run after the user has selected them in the menu "Userscripts" |

```json
"attach": { "auto": ["official/wide-video"], "manual": "*" }
```

The preinstalled plug-in "Web Downloads" uses `"manual": "*"`, so the user can run any attached script in its browser.
