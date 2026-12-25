---
title: indium.on
nav: `indium.on`
description: App 送來的事件：分頁、下載、找到的媒體、任務、設定。
---
# `indium.on()`

```ts
indium.on(event: string, fn: (e: object) => any): void
```

註冊事件的處理函式。同一個事件只留最後註冊的。

| | |
|---|---|
| 可用 | UI。`settings` 全部都有，`task` 還有守護進程 |

`task` 和 `settings` 只送給正在跑的程式。其他事件會啟動 UI 的程式。每個事件都有 `type`，就是事件的名稱。

{{summary}}

## `tabCreated`

開了新分頁。

| 屬性 | 型別 | |
|---|---|---|
| `tab` | [`Tab`](browser.md#tab) | |
| `reason` | `'user' \| 'window' \| 'link' \| 'plugin'` | `window` 是網頁開的視窗 |
| `url` | `string \| null` | |
| `opener` | `Tab \| null` | |

## `tabActivated`

切換了分頁。屬性：`tab`。

## `tabTransferred`

分頁[交給任務](types.md#分頁)了。屬性：`tab`。

## `tabClosed`

分頁關了。

| 屬性 | 型別 | |
|---|---|---|
| `tab` | [`Tab`](browser.md#tab) | |
| `by` | `'user' \| 'page' \| 'plugin' \| 'task'` | |

## `navigation`

分頁換頁。

| 屬性 | 型別 | |
|---|---|---|
| `tab` | [`Tab`](browser.md#tab) | |
| `state` | `'committed' \| 'finished' \| 'failed'` | |
| `error` | `string` | `failed` 時才有 |

## `toolbar`

按了沒有面板的[工具列按鈕](manifest.md#browser)。

| 屬性 | 型別 | |
|---|---|---|
| `button` | `string` | 按鈕的 id |
| `tab` | `Tab \| null` | 目前的分頁 |

## `menu`

按了長按連結選單裡[自己的項目](permissions.md#web)。

| 屬性 | 型別 | |
|---|---|---|
| `item` | `string` | 項目的 id |
| `url` | `string` | 連結 |
| `tab` | [`Tab`](browser.md#tab) | |

## `message`

[腳本](scripts.md)呼叫了 [`host.post()`](scripts.md#hostpost)。

| 屬性 | 型別 | |
|---|---|---|
| `data` | `any` | |
| `url` | `string \| null` | 網頁或 iframe 的網址 |
| `mainFrame` | `boolean` | |
| `tab` | [`Tab`](browser.md#tab) | |

## `download`

網頁要打開或下載一個回應。[`web.downloads`](permissions.md#web) 設成 `event` 時才送。

| 屬性 | 型別 | |
|---|---|---|
| `ref` | `string` | [代號](types.md#代號) |
| `asked` | `boolean` | 使用者或網頁明說要下載 |
| `by` | `'page' \| 'user'` | |
| `url`、`method` | `string` | |
| `content` | `'http' \| 'blob' \| 'data' \| 'other'` | |
| `response` | `object` | `status`、`name`、`type`、`size`、`attachment`（標明是附件）、`canShow`（瀏覽器能顯示） |
| `can` | `object` | `reissue`（能重新送出）、`resume`（能續傳）、`background`（能在背景下載） |
| `tab` | [`Tab`](browser.md#tab) | |

用 `ref` 呼叫 [`tasks.create`](tasks.md#create) 就下載；沒有呼叫，網頁照常打開。網頁在等，5 秒內沒有回答就照 `on` 的規則，代號也失效。

```js
indium.on('download', async (e) => {
  const { attachment, canShow, type } = e.response;
  if (e.asked || attachment || !canShow || type === 'application/pdf') {
    await indium.tasks.create({ files: [{ ref: e.ref }] });
  }
});
```

## `openApp`

網頁要去別的網站，或 App 自己的網址。[`web.openApps`](permissions.md#web) 設成 `event` 時才送。

| 屬性 | 型別 | |
|---|---|---|
| `url` | `string` | |
| `tab` | [`Tab`](browser.md#tab) | |

回傳 `true`，有 App 認得就跳過去。其他的都留在網頁裡開。網頁在等，5 秒內沒有回答就不跳。

```js
indium.on('openApp', ({ url }) => url.startsWith('https://maps.apple.com/'));
```

## `sniff`

找到影片或聲音。[`web.sniff`](permissions.md#web) 有宣告的才送。

屬性是 [`FoundMedia`](browser.md#foundmedia) 的，加上 `tab`。

```js
indium.on('sniff', async (e) => {
  const found = await e.tab.requests();
  await indium.browser.setBadge('media', found.length);
});
```

## `fullscreen`

影片要進全螢幕，[偵測](browser.md#detect)打開時才送。影片會停下來等。

| 屬性 | 型別 | |
|---|---|---|
| `ref` | `string` | [代號](types.md#代號) |
| `media` | `'hls' \| 'dash' \| 'video' \| 'audio' \| 'mse'` | |
| `url` | `string \| null` | 影片的網址。MSE 和網頁自己做的檔案（`blob:`）是 `null` |
| `title` | `string` | 網頁的標題 |
| `response` | `{ type?: string; size?: number }` | |
| `duration` | `number \| null` | 影片長度，秒。直播的不準 |
| `currentTime` | `number \| null` | 播到哪裡，秒 |
| `tab` | [`Tab`](browser.md#tab) | |

用 `ref` 呼叫 `tasks.create`，使用者同意就下載這個影片，影片停在原地。取消、或沒有建立任務，就進全螢幕。

`mse` 的會從目前位置接手，分頁[變成任務的](types.md#分頁)；`options` 可以寫範圍和連播，看 [`builtin/webmse` 的選項](types.md#內建引擎的選項)。

攝影機、視訊通話和 DRM 的影片不送，直接進全螢幕。

```js
indium.on('fullscreen', async (e) => {
  await indium.tasks.create({ files: [{ ref: e.ref, name: `${e.title}.mp4` }] });
});
```

## `mediaSource`

網頁要用 MSE 播放，[錄製](browser.md#record)打開時才送。

| 屬性 | 型別 | |
|---|---|---|
| `ref` | `string` | [代號](types.md#代號) |
| `title` | `string` | |
| `url` | `string \| null` | |
| `tab` | [`Tab`](browser.md#tab) | |

用 `ref` 呼叫 `tasks.create` 就開始錄，分頁[變成任務的](types.md#分頁)。影片會等使用者回答；取消就照原本的方式播。錄製中不要換頁。

`options` 可以寫範圍和連播，看 [`builtin/webmse` 的選項](types.md#內建引擎的選項)。

```js
indium.on('mediaSource', async (e) => {
  await indium.tasks.create({ name: e.title, files: [{ ref: e.ref }] });
});
```

## `page`

UI 用 [`indium.web`](web.md) 開的網頁有消息。屬性和 [`PageEvent`](web.md#pageevent) 一樣，事件的種類在 `type`。

## `task`

這個插件的任務換了狀態，或被刪掉。進度不會送。

屬性：`task`（[`TaskSummary`](tasks.md#tasksummary)）。

## `settings`

使用者存了設定。

| 屬性 | 型別 | |
|---|---|---|
| `settings` | `object` | 新的值，和 `indium.settings` 一樣 |
| `changed` | `string[]` | 改了的名稱 |

```js
indium.on('settings', ({ settings, changed }) => {
  if (changed.includes('quality')) indium.log(settings.quality);
});
```
