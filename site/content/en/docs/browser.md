---
title: Browser
nav: Browser
description: The plug-in's own browser, with functions and events for tabs, the toolbar, downloads and media.
---
# Browser

A plug-in can provide a browser of its own in which the user visits websites and downloads from web pages. The app provides the address bar, the tabs and the count of downloads. The plug-in declares the buttons of the toolbar and the websites that can be opened, and receives the events of the browser with [`indium.on()`](ui.md#on).

| Item | Content |
|---|---|
| Available in | UI, daemon |
| Declaration | [`browser`](manifest.md#browser), or a [page whose content is a URL](manifest.md#page) |
| Permission | [`web`](permissions.md#web) |

{{summary}}

## `browser.tabs()`

```ts
indium.browser.tabs(): Promise<Tab[]>
```

{{call browser.tabs}}

Returns all tabs, including those that were transferred to a task.

## `browser.open()`

```ts
indium.browser.open(options?: { url?: string; active?: boolean }): Promise<Tab>
```

{{call browser.open}}

Opens a new tab.

| Property | Type | Default | Description |
|---|---|---|---|
| `url` | `string` | `browser.home` | The URL to open, http or https |
| `active` | `boolean` | `true` | Whether to switch to the new tab |

A plug-in whose page is a URL has no tabs. There, the call throws a `MessageError`.

## `browser.present()`

```ts
indium.browser.present(): Promise<void>
```

{{call browser.present}}

Closes the panel and brings the browser to the front. The plug-in's screen must be open.

## `browser.setBadge()`

```ts
indium.browser.setBadge(button: string, text?: string | number): Promise<void>
```

{{call browser.setBadge}}

Sets the badge on a button of the toolbar. A badge has up to 4 characters. Empty text removes it.

## `browser.openPanel()`

```ts
indium.browser.openPanel(button: string): Promise<void>
```

{{call browser.openPanel}}

Opens the panel of a button in the toolbar. The browser must be visible.

## `browser.closePanel()`

```ts
indium.browser.closePanel(): Promise<void>
```

{{call browser.closePanel}}

Closes the open panel.

## `browser.detect()`

```ts
indium.browser.detect(kind: 'fullscreen', on?: boolean): Promise<boolean | null>
```

{{call browser.detect}}

Turns the detection of full screen on or off and returns its state. Without `on`, it only returns the state. The app remembers this setting. The result is `null` if it was never set.

While detection is on, the app sends the event [`fullscreen`](#fullscreen) when a video on a web page is about to enter full screen, whatever its format. A site that enlarges its player to the whole page does not count as full screen. The function needs `fullscreen` in `web.sniff`. The current page reloads when the state changes.

## `browser.record()`

```ts
indium.browser.record(kind: 'mse', on?: boolean): Promise<boolean | null>
```

{{call browser.record}}

Turns MSE recording on or off and returns its state. Without `on`, it only returns the state. The app remembers this setting. The result is `null` if it was never set.

With MSE (Media Source Extensions), a program in the web page supplies the video piece by piece. Such videos have no URL that could be downloaded. While recording is on, the app sends the event [`mediaSource`](#mediasource) when a page wants to play with MSE, and the video does not play before the program has answered. The function needs `mse` in `web.sniff`. The current page reloads when the state changes. Recording only supports segmented MP4 and does not support DRM.

## `browser.backgroundRoute()`

```ts
indium.browser.backgroundRoute(options?: { timeout?: number } | false): Promise<boolean>
```

{{call browser.backgroundRoute}}

Makes the app download the next navigation in the background. This is meant for links that are certain to become downloads.

`timeout` is how long this applies, from 5 to 600 seconds, 60 by default. `false` cancels it. The function needs `web.downloads` or `web.sniff` and throws a `MessageError` without them.

## `Tab`

{{call tab.navigate tab.back tab.forward tab.reload tab.stop tab.activate tab.close tab.state tab.requests tab.evaluate}}

A tab of the browser. The properties of the object show the state at the time it was returned and do not change later. [`state()`](#tab) returns the current state.

| Property | Type | Description |
|---|---|---|
| `kind`, `id`, `title` | `string` | The kind, the identifier and the title. `kind` is `tab`, see [handle](types.md#handle) |
| `url` | `string \| null` | The current URL |
| `loading`, `active` | `boolean` | Whether the tab is loading, and whether it is the one on screen |
| `progress` | `number` | The progress of loading, from 0 to 1 |
| `discarded` | `boolean` | The page is not loaded, for example in a tab restored after the app was restarted. `activate()` or `navigate()` must be called before `evaluate` can be used |
| `task` | `boolean` | Whether the tab was [transferred to a task](types.md#tabs) |

| Function | Returns | Description |
|---|---|---|
| `navigate(url: string)` | `Promise<void>` | Opens a URL |
| `back()`, `forward()`, `reload()`, `stop()` | `Promise<void>` | Goes back, goes forward, reloads, stops loading |
| `activate()`, `close()` | `Promise<void>` | Switches to this tab, closes it. Not possible for tabs that were transferred to a task |
| `state()` | `Promise<Tab>` | Returns the current state |
| `requests()` | `Promise<FoundMedia[]>` | Returns the [media found](#foundmedia) on the current page, the earlier ones first. The list starts anew after navigation |
| `evaluate(script, arg?)` | `Promise<any>` | Runs a program in the page and returns the result |

After the tab was closed, these functions throw an `InvalidStateError`.

The `script` of **`evaluate`** is a function, or the body of a function as text, which gets its parameter as `arg`. A function is converted to text and sent to the page, so it cannot use variables from outside. `arg` and the result must be convertible to JSON. The program can access the content of the page but cannot see the variables of the page's programs. To access them, declare [`web.script: "page"`](permissions.md#web).

```js
const title = await tab.evaluate(() => document.title);
await tab.evaluate((selector) => document.querySelector(selector).click(), '#next');
```

## `FoundMedia`

A video or audio that `web.sniff` found in a page.

| Property | Type | Description |
|---|---|---|
| `ref` | `string` | The [reference](types.md#references) with which a download is created. It is valid until the tab is closed |
| `media` | `'hls' \| 'dash' \| 'video' \| 'audio'` | The kind of media |
| `url` | `string` | The URL of the media |
| `response` | `{ type?: string; size?: number }` | The type and the size in the server's response |
| `playing` | `boolean` | Whether the page is playing it. Only `requests()` provides this, and only with `fullscreen` in `web.sniff` |

## Events

{{called daemon.browser}}

Handlers for events of the browser are registered with [`indium.on(name, handler)`](ui.md#on). An event starts the program if it is not running.

| Event | Sent when |
|---|---|
| [`tabCreated`](#tabcreated), [`tabActivated`](#tabactivated), [`tabTransferred`](#tabtransferred), [`tabClosed`](#tabclosed) | The state of a tab changes |
| [`navigation`](#navigation) | A tab navigates |
| [`toolbar`](#toolbar), [`menu`](#menu) | The user presses a button of the toolbar or chooses an item of the long-press menu |
| [`message`](#message) | A page script sends data |
| [`download`](#download) | A page wants to download a file |
| [`sniff`](#sniff), [`fullscreen`](#fullscreen), [`mediaSource`](#mediasource) | Video or audio is found or played |
| [`openApp`](#openapp) | A page wants to open another app |

### `tabCreated`

Sent when a new tab opens.

| Property | Type | Description |
|---|---|---|
| `tab` | [`Tab`](browser.md#tab) | The new tab |
| `reason` | `'user' \| 'window' \| 'link' \| 'plugin'` | Why it opened: the user, a window that a page opened, a link, or the plug-in |
| `url` | `string \| null` | The URL of the tab |
| `opener` | `Tab \| null` | The tab that opened it |

### `tabActivated`

Sent when another tab becomes active. The property `tab` is that tab.

### `tabTransferred`

Sent when a tab was [transferred to a task](types.md#tabs). The property `tab` is that tab.

### `tabClosed`

Sent when a tab was closed.

| Property | Type | Description |
|---|---|---|
| `tab` | [`Tab`](browser.md#tab) | The closed tab |
| `by` | `'user' \| 'page' \| 'plugin' \| 'task'` | Who closed it: the user, the page, the plug-in or the task |

### `navigation`

Sent when a tab navigates, several times during one navigation.

| Property | Type | Description |
|---|---|---|
| `tab` | [`Tab`](browser.md#tab) | The tab |
| `state` | `'committed' \| 'finished' \| 'failed'` | The new page begins to show, has finished loading, or failed to load |
| `error` | `string` | The reason of a failure. Only present for `failed` |

### `toolbar`

Sent when the user presses a [button of the toolbar](manifest.md#browser) that has no panel.

| Property | Type | Description |
|---|---|---|
| `button` | `string` | The id of the button |
| `tab` | `Tab \| null` | The current tab |

### `menu`

Sent when the user chooses a [custom item](permissions.md#web) in the menu for a long press on a link.

| Property | Type | Description |
|---|---|---|
| `item` | `string` | The id of the item |
| `url` | `string` | The URL of the link |
| `tab` | [`Tab`](browser.md#tab) | The tab with the link |

### `message`

Sent when a [page script](scripts.md) calls [`host.post()`](scripts.md#hostpost).

| Property | Type | Description |
|---|---|---|
| `data` | `any` | The data that the script sent |
| `url` | `string \| null` | The URL of the page or iframe in which the script runs |
| `mainFrame` | `boolean` | Whether the script runs in the main page and not in an iframe |
| `tab` | [`Tab`](browser.md#tab) | The tab with the page |

### `download`

Sent when a page is about to open or download a response, but only if [`web.downloads`](permissions.md#web) is `event`.

| Property | Type | Description |
|---|---|---|
| `ref` | `string` | The [reference](types.md#references) with which a download is created |
| `asked` | `boolean` | Whether the user or the page explicitly asked for a download |
| `by` | `'page' \| 'user'` | Whether the page or the user started it |
| `url`, `method` | `string` | The URL and the method of the request |
| `content` | `'http' \| 'blob' \| 'data' \| 'other'` | Where the content comes from |
| `response` | `object` | Information about the response: `status`, `name`, `type`, `size`, `attachment` (whether the server marked it as an attachment) and `canShow` (whether the browser can show it) |
| `can` | `object` | The possible ways to download: `reissue` (the request can be sent again without the page), `resume` (the download can be resumed) and `background` (it can run in the background) |
| `tab` | [`Tab`](browser.md#tab) | The tab with the page |

To download, call [`tasks.create`](tasks.md#taskscreate) with `ref`. Without this call, the page opens the response as usual. The page waits for the decision of the program. After 5 seconds without an answer, the app follows the rules of `on`, and the reference expires.

```js
indium.on('download', async (e) => {
  const { attachment, canShow, type } = e.response;
  if (e.asked || attachment || !canShow || type === 'application/pdf') {
    await indium.tasks.create({ files: [{ ref: e.ref }] });
  }
});
```

### `openApp`

Sent when a page wants to go to another website or to a URL that belongs to another app, but only if [`web.openApps`](permissions.md#web) is `event`.

| Property | Type | Description |
|---|---|---|
| `url` | `string` | The URL |
| `tab` | [`Tab`](browser.md#tab) | The tab with the page |

If the handler returns `true` and an app handles this URL, that app opens. In all other cases, the URL opens in the page. The page waits for the decision of the program. After 5 seconds without an answer, no other app is opened.

```js
indium.on('openApp', ({ url }) => url.startsWith('https://maps.apple.com/'));
```

### `sniff`

Sent when video or audio is found in a page, but only for kinds declared in [`web.sniff`](permissions.md#web).

The event has the properties of [`FoundMedia`](browser.md#foundmedia) and `tab`.

```js
indium.on('sniff', async (e) => {
  const found = await e.tab.requests();
  await indium.browser.setBadge('media', found.length);
});
```

### `fullscreen`

Sent when a video is about to enter full screen, but only while [detection](#browserdetect) is on. The video pauses and waits for the program.

| Property | Type | Description |
|---|---|---|
| `ref` | `string` | The [reference](types.md#references) with which a download is created |
| `media` | `'hls' \| 'dash' \| 'video' \| 'audio' \| 'mse'` | The kind of video |
| `url` | `string \| null` | The URL of the video. It is `null` for MSE and for files that the page made itself (`blob:`) |
| `title` | `string` | The title of the page |
| `response` | `{ type?: string; size?: number }` | The type and the size in the server's response |
| `duration` | `number \| null` | The length of the video in seconds. It is not accurate for live streams |
| `currentTime` | `number \| null` | The position of playback in seconds |
| `tab` | [`Tab`](browser.md#tab) | The tab with the page |

If the program calls `tasks.create` with `ref` and the user agrees, the app downloads the video, and the video stays where it is. If the user cancels, or no task is created, the video enters full screen.

For `mse`, recording begins at the current position, and the tab is [transferred to the task](types.md#tabs). `options` can set a range and continuous recording, see the [options of `builtin/webmse`](types.md#options-of-the-built-in-engines).

Cameras, video calls and videos with DRM do not send this event. They enter full screen directly.

```js
indium.on('fullscreen', async (e) => {
  await indium.tasks.create({ files: [{ ref: e.ref, name: `${e.title}.mp4` }] });
});
```

### `mediaSource`

Sent when a page wants to play a video with MSE, but only while [recording](#browserrecord) is on.

| Property | Type | Description |
|---|---|---|
| `ref` | `string` | The [reference](types.md#references) with which recording starts |
| `title` | `string` | The title of the page |
| `url` | `string \| null` | The URL of the page |
| `tab` | [`Tab`](browser.md#tab) | The tab with the page |

Recording starts when the program calls `tasks.create` with `ref`, and the tab is [transferred to the task](types.md#tabs). The video waits for the user's answer. If the user cancels, it plays as usual. The page should not navigate while it is being recorded.

`options` can set a range and continuous recording, see the [options of `builtin/webmse`](types.md#options-of-the-built-in-engines).

```js
indium.on('mediaSource', async (e) => {
  await indium.tasks.create({ name: e.title, files: [{ ref: e.ref }] });
});
```

## Example

This plug-in shows the number of pictures in a page on a button of the toolbar. Pressing the button downloads all of them.

{{file examples/pictures/plugin.json}}

{{file examples/pictures/count.js}}

{{file examples/pictures/operation.js}}
