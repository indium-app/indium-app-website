---
title: 瀏覽器
nav: 瀏覽器
description: 插件自己的瀏覽器：分頁、工具列、下載和找到的媒體。
---
# 瀏覽器

| | |
|---|---|
| 可用 | UI、守護進程 |
| 宣告 | [`browser`](manifest.md#browser)，或[網址的畫面](manifest.md#page) |
| 權限 | [`web`](permissions.md#web) |

網址列、分頁、下載數由 App 做。你宣告按鈕和能去的網站，用 [`indium.on()`](ui.md#on) 收事件。

{{summary}}

## `browser.tabs()`

```ts
indium.browser.tabs(): Promise<Tab[]>
```

{{call browser.tabs}}

全部的分頁，包括已經交給任務的。

## `browser.open()`

```ts
indium.browser.open(options?: { url?: string; active?: boolean }): Promise<Tab>
```

{{call browser.open}}

開新分頁。

| 屬性 | 型別 | 預設 | |
|---|---|---|---|
| `url` | `string` | `browser.home` | http 或 https |
| `active` | `boolean` | `true` | 切換到它 |

畫面是一個網站的插件沒有分頁可以開，丟出 `MessageError`。

## `browser.present()`

```ts
indium.browser.present(): Promise<void>
```

{{call browser.present}}

關掉面板，讓瀏覽器回到前面。插件的畫面要開著。

## `browser.setBadge()`

```ts
indium.browser.setBadge(button: string, text?: string | number): Promise<void>
```

{{call browser.setBadge}}

設定工具列按鈕上的標記，最多 4 個字。空的就拿掉。

## `browser.openPanel()`

```ts
indium.browser.openPanel(button: string): Promise<void>
```

{{call browser.openPanel}}

打開按鈕的面板。瀏覽器要在畫面上。

## `browser.closePanel()`

```ts
indium.browser.closePanel(): Promise<void>
```

{{call browser.closePanel}}

關掉面板。

## `browser.detect()`

```ts
indium.browser.detect(kind: 'fullscreen', on?: boolean): Promise<boolean | null>
```

{{call browser.detect}}

開關全螢幕偵測，回傳現在的值。不寫 `on` 只回傳。App 會記住；還沒設定過是 `null`。

打開後，影片要進全螢幕時送 [`fullscreen`](#fullscreen) 事件，不管它播的是什麼。網站自己把播放器放大到整頁的不算。要宣告 `web.sniff` 的 `fullscreen`。改變時目前的網頁會重新載入。

## `browser.record()`

```ts
indium.browser.record(kind: 'mse', on?: boolean): Promise<boolean | null>
```

{{call browser.record}}

開關 MSE 錄製，回傳現在的值。不寫 `on` 只回傳。App 會記住；還沒設定過是 `null`。

打開後，網頁要用 MSE 播放時送 [`mediaSource`](#mediasource) 事件，回答之前影片不會播。要宣告 `web.sniff` 的 `mse`。改變時目前的網頁會重新載入。只支援 MP4 分段，不支援 DRM。

## `browser.backgroundRoute()`

```ts
indium.browser.backgroundRoute(options?: { timeout?: number } | false): Promise<boolean>
```

{{call browser.backgroundRoute}}

下一次換頁由 App 在背景抓，給一定會變成下載的連結用。

`timeout` 是有效的秒數，5 到 600，預設 60。`false` 取消。要宣告 `web.downloads` 或 `web.sniff`，沒有就丟出 `MessageError`。

## `Tab`

{{call tab.navigate tab.back tab.forward tab.reload tab.stop tab.activate tab.close tab.state tab.requests tab.evaluate}}

分頁。屬性是拿到它時的狀態，[`state()`](#tab) 給最新的。

| 屬性 | 型別 | |
|---|---|---|
| `kind`、`id`、`title` | `string` | `kind` 是 `tab`，見 [handle](types.md#handle) |
| `url` | `string \| null` | |
| `loading`、`active` | `boolean` | |
| `progress` | `number` | 載入進度，0 到 1 |
| `discarded` | `boolean` | 網頁還沒載入（App 重開後還原的分頁）。`activate()` 或 `navigate()` 之後才能 `evaluate` |
| `task` | `boolean` | 已經[交給任務](types.md#分頁) |

| 函式 | 回傳 | |
|---|---|---|
| `navigate(url: string)` | `Promise<void>` | |
| `back()`、`forward()`、`reload()`、`stop()` | `Promise<void>` | |
| `activate()`、`close()` | `Promise<void>` | 切換、關掉。交給任務的分頁不行 |
| `state()` | `Promise<Tab>` | |
| `requests()` | `Promise<FoundMedia[]>` | 這一頁[找到的媒體](#foundmedia)，舊的在前。換頁後重新算 |
| `evaluate(script, arg?)` | `Promise<any>` | 在網頁裡執行 |

分頁關掉後，丟出 `InvalidStateError`。

**`evaluate`** 的 `script` 是函式，或一段函式的內容（用 `arg` 拿參數）。函式會轉成文字送進網頁，看不到外面的變數。`arg` 和結果都要能轉成 JSON。它看得到網頁的內容，看不到網頁自己的變數；要看得到，宣告 [`web.script: "page"`](permissions.md#web)。

```js
const title = await tab.evaluate(() => document.title);
await tab.evaluate((selector) => document.querySelector(selector).click(), '#next');
```

## `FoundMedia`

`web.sniff` 找到的影片或聲音。

| 屬性 | 型別 | |
|---|---|---|
| `ref` | `string` | [代號](types.md#代號)。分頁關掉前都能用 |
| `media` | `'hls' \| 'dash' \| 'video' \| 'audio'` | |
| `url` | `string` | |
| `response` | `{ type?: string; size?: number }` | |
| `playing` | `boolean` | 網頁正在播它。只有 `requests()` 有，要宣告 `web.sniff` 的 `fullscreen` |

## 事件

{{called daemon.browser}}

用 [`indium.on(名稱, 處理函式)`](ui.md#on) 註冊。沒在跑的程式會被啟動。

| 事件 | |
|---|---|
| [`tabCreated`](#tabcreated)、[`tabActivated`](#tabactivated)、[`tabTransferred`](#tabtransferred)、[`tabClosed`](#tabclosed) | 分頁 |
| [`navigation`](#navigation) | 換頁 |
| [`toolbar`](#toolbar)、[`menu`](#menu) | 使用者按了按鈕、長按選單 |
| [`message`](#message) | 網頁腳本送來的 |
| [`download`](#download) | 網頁要下載 |
| [`sniff`](#sniff)、[`fullscreen`](#fullscreen)、[`mediaSource`](#mediasource) | 影片和聲音 |
| [`openApp`](#openapp) | 網頁要打開別的 App |

### `tabCreated`

開了新分頁。

| 屬性 | 型別 | |
|---|---|---|
| `tab` | [`Tab`](browser.md#tab) | |
| `reason` | `'user' \| 'window' \| 'link' \| 'plugin'` | `window` 是網頁開的視窗 |
| `url` | `string \| null` | |
| `opener` | `Tab \| null` | |

### `tabActivated`

切換了分頁。屬性：`tab`。

### `tabTransferred`

分頁[交給任務](types.md#分頁)了。屬性：`tab`。

### `tabClosed`

分頁關了。

| 屬性 | 型別 | |
|---|---|---|
| `tab` | [`Tab`](browser.md#tab) | |
| `by` | `'user' \| 'page' \| 'plugin' \| 'task'` | |

### `navigation`

分頁換頁。

| 屬性 | 型別 | |
|---|---|---|
| `tab` | [`Tab`](browser.md#tab) | |
| `state` | `'committed' \| 'finished' \| 'failed'` | |
| `error` | `string` | `failed` 時才有 |

### `toolbar`

按了沒有面板的[工具列按鈕](manifest.md#browser)。

| 屬性 | 型別 | |
|---|---|---|
| `button` | `string` | 按鈕的 id |
| `tab` | `Tab \| null` | 目前的分頁 |

### `menu`

按了長按連結選單裡[自己的項目](permissions.md#web)。

| 屬性 | 型別 | |
|---|---|---|
| `item` | `string` | 項目的 id |
| `url` | `string` | 連結 |
| `tab` | [`Tab`](browser.md#tab) | |

### `message`

[腳本](scripts.md)呼叫了 [`host.post()`](scripts.md#hostpost)。

| 屬性 | 型別 | |
|---|---|---|
| `data` | `any` | |
| `url` | `string \| null` | 網頁或 iframe 的網址 |
| `mainFrame` | `boolean` | |
| `tab` | [`Tab`](browser.md#tab) | |

### `download`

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

用 `ref` 呼叫 [`tasks.create`](tasks.md#taskscreate) 就下載；沒有呼叫，網頁照常打開。網頁在等，5 秒內沒有回答就照 `on` 的規則，代號也失效。

```js
indium.on('download', async (e) => {
  const { attachment, canShow, type } = e.response;
  if (e.asked || attachment || !canShow || type === 'application/pdf') {
    await indium.tasks.create({ files: [{ ref: e.ref }] });
  }
});
```

### `openApp`

網頁要去別的網站，或 App 自己的網址。[`web.openApps`](permissions.md#web) 設成 `event` 時才送。

| 屬性 | 型別 | |
|---|---|---|
| `url` | `string` | |
| `tab` | [`Tab`](browser.md#tab) | |

回傳 `true`，有 App 認得就跳過去。其他的都留在網頁裡開。網頁在等，5 秒內沒有回答就不跳。

```js
indium.on('openApp', ({ url }) => url.startsWith('https://maps.apple.com/'));
```

### `sniff`

找到影片或聲音。[`web.sniff`](permissions.md#web) 有宣告的才送。

屬性是 [`FoundMedia`](browser.md#foundmedia) 的，加上 `tab`。

```js
indium.on('sniff', async (e) => {
  const found = await e.tab.requests();
  await indium.browser.setBadge('media', found.length);
});
```

### `fullscreen`

影片要進全螢幕，[偵測](#browserdetect)打開時才送。影片會停下來等。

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

### `mediaSource`

網頁要用 MSE 播放，[錄製](#browserrecord)打開時才送。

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

## 範例

{{file examples/pictures/plugin.json}}

{{file examples/pictures/count.js}}

{{file examples/pictures/operation.js}}
