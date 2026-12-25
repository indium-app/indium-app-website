---
title: indium.browser
nav: `indium.browser`
description: 插件的瀏覽器：分頁、工具列、錄製。
---
# `indium.browser`

| | |
|---|---|
| 可用 | UI、守護進程 |
| 宣告 | [`browser`](manifest.md#browser)，或[網址的畫面](manifest.md#page) |
| 權限 | [`web`](permissions.md#web) |

網址列、分頁、下載數由 Indium 做。分頁的動靜見[事件](events.md)。

{{summary}}

## `tabs()`

```ts
indium.browser.tabs(): Promise<Tab[]>
```

全部的分頁，包括已經交給任務的。

## `open()`

```ts
indium.browser.open(options?: { url?: string; active?: boolean }): Promise<Tab>
```

開新分頁。

| 屬性 | 型別 | 預設 | |
|---|---|---|---|
| `url` | `string` | `browser.home` | http 或 https |
| `active` | `boolean` | `true` | 切換到它 |

畫面是一個網站的插件沒有分頁可以開，丟出 `MessageError`。

## `present()`

```ts
indium.browser.present(): Promise<void>
```

關掉面板，讓瀏覽器回到前面。插件的畫面要開著。

## `setBadge()`

```ts
indium.browser.setBadge(button: string, text?: string | number): Promise<void>
```

設定工具列按鈕上的標記，最多 4 個字。空的就拿掉。

## `openPanel()`

```ts
indium.browser.openPanel(button: string): Promise<void>
```

打開按鈕的面板。瀏覽器要在畫面上。

## `closePanel()`

```ts
indium.browser.closePanel(): Promise<void>
```

關掉面板。

## `detect()`

```ts
indium.browser.detect(kind: 'fullscreen', on?: boolean): Promise<boolean | null>
```

開關全螢幕偵測，回傳現在的值。不寫 `on` 只回傳。app 會記住；還沒設定過是 `null`。

打開後，影片要進全螢幕時送 [`fullscreen`](events.md#fullscreen) 事件，不管它播的是什麼。網站自己把播放器放大到整頁的不算。要宣告 `web.sniff` 的 `fullscreen`。改變時目前的網頁會重新載入。

## `record()`

```ts
indium.browser.record(kind: 'mse', on?: boolean): Promise<boolean | null>
```

開關 MSE 錄製，回傳現在的值。不寫 `on` 只回傳。app 會記住；還沒設定過是 `null`。

打開後，網頁要用 MSE 播放時送 [`mediaSource`](events.md#mediasource) 事件，回答之前影片不會播。要宣告 `web.sniff` 的 `mse`。改變時目前的網頁會重新載入。只支援 MP4 分段，不支援 DRM。

## `backgroundRoute()`

```ts
indium.browser.backgroundRoute(options?: { timeout?: number } | false): Promise<boolean>
```

下一次換頁由 Indium 在背景抓，給一定會變成下載的連結用。

`timeout` 是有效的秒數，5 到 600，預設 60。`false` 取消。要宣告 `web.downloads` 或 `web.sniff`，沒有就丟出 `MessageError`。

## `Tab`

分頁。屬性是拿到它時的狀態，[`state()`](#tab) 給最新的。

| 屬性 | 型別 | |
|---|---|---|
| `kind`、`id`、`title` | `string` | `kind` 是 `tab`，見 [handle](handle.md) |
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

## 範例

{{file examples/pictures/plugin.json}}

{{file examples/pictures/count.js}}

{{file examples/pictures/operation.js}}
