---
title: 瀏覽器
nav: 瀏覽器
description: 插件自己的瀏覽器，以及分頁、工具列、下載和媒體的函式與事件。
---
# 瀏覽器

插件可以提供一個自己的瀏覽器，讓使用者瀏覽網站並從網頁下載。App 提供網址列、分頁和下載數量的顯示。插件宣告工具列的按鈕和可以前往的網站，並用 [`indium.on()`](ui.md#on) 接收瀏覽器的事件。

| 項目 | 內容 |
|---|---|
| 可用的程式 | UI、守護進程 |
| 宣告 | [`browser`](manifest.md#browser)，或[內容是網址的頁面](manifest.md#page) |
| 權限 | [`web`](permissions.md#web) |

{{summary}}

## `browser.tabs()`

```ts
indium.browser.tabs(): Promise<Tab[]>
```

{{call browser.tabs}}

取得所有的分頁，包括已經轉移給任務的分頁。

## `browser.open()`

```ts
indium.browser.open(options?: { url?: string; active?: boolean }): Promise<Tab>
```

{{call browser.open}}

打開一個新分頁。

| 屬性 | 型別 | 預設 | 說明 |
|---|---|---|---|
| `url` | `string` | `browser.home` | 要打開的網址，必須是 http 或 https |
| `active` | `boolean` | `true` | 是否切換到新分頁 |

頁面內容是一個網址的插件沒有分頁功能，呼叫時會丟出 `MessageError`。

## `browser.present()`

```ts
indium.browser.present(): Promise<void>
```

{{call browser.present}}

關閉面板，讓瀏覽器回到最前面。呼叫時插件的畫面必須開著。

## `browser.setBadge()`

```ts
indium.browser.setBadge(button: string, text?: string | number): Promise<void>
```

{{call browser.setBadge}}

設定工具列按鈕上的標記。標記最多 4 個字，內容是空的時候會移除標記。

## `browser.openPanel()`

```ts
indium.browser.openPanel(button: string): Promise<void>
```

{{call browser.openPanel}}

打開工具列按鈕的面板。呼叫時瀏覽器必須顯示在畫面上。

## `browser.closePanel()`

```ts
indium.browser.closePanel(): Promise<void>
```

{{call browser.closePanel}}

關閉目前打開的面板。

## `browser.detect()`

```ts
indium.browser.detect(kind: 'fullscreen', on?: boolean): Promise<boolean | null>
```

{{call browser.detect}}

開啟或關閉全螢幕偵測，並回傳目前的狀態。省略 `on` 時只回傳狀態。App 會記住這項設定，從未設定過時回傳 `null`。

偵測開啟後，網頁上的影片要進入全螢幕時，App 會送出 [`fullscreen`](#fullscreen) 事件，不論影片的格式。網站把播放器放大到整個頁面不算進入全螢幕。使用這個函式需要在 `web.sniff` 宣告 `fullscreen`。狀態改變時，目前的網頁會重新載入。

## `browser.record()`

```ts
indium.browser.record(kind: 'mse', on?: boolean): Promise<boolean | null>
```

{{call browser.record}}

開啟或關閉 MSE 錄製，並回傳目前的狀態。省略 `on` 時只回傳狀態。App 會記住這項設定，從未設定過時回傳 `null`。

MSE（Media Source Extensions）是網頁用程式逐段提供影片的播放方式，這類影片沒有可以直接下載的網址。錄製開啟後，網頁要用 MSE 播放時，App 會送出 [`mediaSource`](#mediasource) 事件，影片在程式回答之前不會播放。使用這個函式需要在 `web.sniff` 宣告 `mse`。狀態改變時，目前的網頁會重新載入。錄製只支援 MP4 分段，不支援 DRM。

## `browser.backgroundRoute()`

```ts
indium.browser.backgroundRoute(options?: { timeout?: number } | false): Promise<boolean>
```

{{call browser.backgroundRoute}}

讓下一次換頁由 App 在背景下載。這個函式適合用在一定會變成下載的連結。

`timeout` 是有效的秒數，範圍是 5 到 600，預設是 60。傳入 `false` 時取消。使用這個函式需要宣告 `web.downloads` 或 `web.sniff`，否則會丟出 `MessageError`。

## `Tab`

{{call tab.navigate tab.back tab.forward tab.reload tab.stop tab.activate tab.close tab.state tab.requests tab.evaluate}}

瀏覽器的一個分頁。物件的屬性是取得當時的狀態，之後不會更新。需要最新的狀態時，呼叫 [`state()`](#tab)。

| 屬性 | 型別 | 說明 |
|---|---|---|
| `kind`、`id`、`title` | `string` | 種類、識別名稱和標題。`kind` 是 `tab`，見 [handle](types.md#handle) |
| `url` | `string \| null` | 目前的網址 |
| `loading`、`active` | `boolean` | 是否正在載入，以及是否是目前顯示的分頁 |
| `progress` | `number` | 載入的進度，範圍是 0 到 1 |
| `discarded` | `boolean` | 網頁尚未載入，例如 App 重新啟動後還原的分頁。必須先呼叫 `activate()` 或 `navigate()`，才能使用 `evaluate` |
| `task` | `boolean` | 分頁是否已經[轉移給任務](types.md#分頁) |

| 函式 | 回傳 | 說明 |
|---|---|---|
| `navigate(url: string)` | `Promise<void>` | 前往一個網址 |
| `back()`、`forward()`、`reload()`、`stop()` | `Promise<void>` | 上一頁、下一頁、重新載入、停止載入 |
| `activate()`、`close()` | `Promise<void>` | 切換到這個分頁、關閉分頁。不能用在已經轉移給任務的分頁 |
| `state()` | `Promise<Tab>` | 取得最新的狀態 |
| `requests()` | `Promise<FoundMedia[]>` | 取得目前網頁[找到的媒體](#foundmedia)，較早找到的在前。換頁後會重新計算 |
| `evaluate(script, arg?)` | `Promise<any>` | 在網頁裡執行程式，並取得結果 |

分頁關閉之後，這些函式會丟出 `InvalidStateError`。

**`evaluate`** 的 `script` 可以是一個函式，也可以是函式內容的文字，文字裡以 `arg` 取得參數。函式會轉換成文字後送進網頁，因此不能使用外部的變數。`arg` 和結果都必須能轉換成 JSON。程式可以存取網頁的內容，但看不到網頁程式的變數。需要存取這些變數時，宣告 [`web.script: "page"`](permissions.md#web)。

```js
const title = await tab.evaluate(() => document.title);
await tab.evaluate((selector) => document.querySelector(selector).click(), '#next');
```

## `FoundMedia`

`web.sniff` 在網頁裡找到的影片或聲音。

| 屬性 | 型別 | 說明 |
|---|---|---|
| `ref` | `string` | 用來建立下載的[代號](types.md#代號)，在分頁關閉之前都有效 |
| `media` | `'hls' \| 'dash' \| 'video' \| 'audio'` | 媒體的種類 |
| `url` | `string` | 媒體的網址 |
| `response` | `{ type?: string; size?: number }` | 伺服器回應的類型和大小 |
| `playing` | `boolean` | 網頁是否正在播放這個媒體。只有 `requests()` 會提供，而且需要在 `web.sniff` 宣告 `fullscreen` |

## 事件

{{called daemon.browser}}

瀏覽器的事件用 [`indium.on(名稱, 處理函式)`](ui.md#on) 註冊。程式沒有執行時，事件會先啟動程式。

| 事件 | 送出的時機 |
|---|---|
| [`tabCreated`](#tabcreated)、[`tabActivated`](#tabactivated)、[`tabTransferred`](#tabtransferred)、[`tabClosed`](#tabclosed) | 分頁的狀態改變 |
| [`navigation`](#navigation) | 分頁換頁 |
| [`toolbar`](#toolbar)、[`menu`](#menu) | 使用者按下工具列的按鈕，或選擇長按選單的項目 |
| [`message`](#message) | 網頁腳本送出資料 |
| [`download`](#download) | 網頁要下載檔案 |
| [`sniff`](#sniff)、[`fullscreen`](#fullscreen)、[`mediaSource`](#mediasource) | 找到或播放影片和聲音 |
| [`openApp`](#openapp) | 網頁要打開其他 App |

### `tabCreated`

打開新分頁時送出。

| 屬性 | 型別 | 說明 |
|---|---|---|
| `tab` | [`Tab`](browser.md#tab) | 新的分頁 |
| `reason` | `'user' \| 'window' \| 'link' \| 'plugin'` | 打開的原因：使用者、網頁打開的視窗、連結或插件 |
| `url` | `string \| null` | 分頁的網址 |
| `opener` | `Tab \| null` | 打開它的分頁 |

### `tabActivated`

切換分頁時送出。屬性 `tab` 是切換到的分頁。

### `tabTransferred`

分頁[轉移給任務](types.md#分頁)時送出。屬性 `tab` 是轉移的分頁。

### `tabClosed`

分頁關閉時送出。

| 屬性 | 型別 | 說明 |
|---|---|---|
| `tab` | [`Tab`](browser.md#tab) | 關閉的分頁 |
| `by` | `'user' \| 'page' \| 'plugin' \| 'task'` | 關閉分頁的是使用者、網頁、插件或任務 |

### `navigation`

分頁換頁時送出。一次換頁會依照進度送出多次。

| 屬性 | 型別 | 說明 |
|---|---|---|
| `tab` | [`Tab`](browser.md#tab) | 換頁的分頁 |
| `state` | `'committed' \| 'finished' \| 'failed'` | 已經開始顯示新網頁、載入完成或載入失敗 |
| `error` | `string` | 失敗的原因，只有 `failed` 時才有 |

### `toolbar`

使用者按下沒有面板的[工具列按鈕](manifest.md#browser)時送出。

| 屬性 | 型別 | 說明 |
|---|---|---|
| `button` | `string` | 按鈕的 id |
| `tab` | `Tab \| null` | 目前的分頁 |

### `menu`

使用者在長按連結的選單裡選擇[自訂的項目](permissions.md#web)時送出。

| 屬性 | 型別 | 說明 |
|---|---|---|
| `item` | `string` | 項目的 id |
| `url` | `string` | 連結的網址 |
| `tab` | [`Tab`](browser.md#tab) | 連結所在的分頁 |

### `message`

[網頁腳本](scripts.md)呼叫 [`host.post()`](scripts.md#hostpost) 時送出。

| 屬性 | 型別 | 說明 |
|---|---|---|
| `data` | `any` | 腳本送出的資料 |
| `url` | `string \| null` | 執行腳本的網頁或 iframe 的網址 |
| `mainFrame` | `boolean` | 腳本是否在主要的網頁執行，而不是 iframe |
| `tab` | [`Tab`](browser.md#tab) | 網頁所在的分頁 |

### `download`

網頁要打開或下載一個回應時送出。只有 [`web.downloads`](permissions.md#web) 設為 `event` 時才會送出。

| 屬性 | 型別 | 說明 |
|---|---|---|
| `ref` | `string` | 用來建立下載的[代號](types.md#代號) |
| `asked` | `boolean` | 使用者或網頁是否明確要求下載 |
| `by` | `'page' \| 'user'` | 觸發下載的是網頁或使用者 |
| `url`、`method` | `string` | 請求的網址和方法 |
| `content` | `'http' \| 'blob' \| 'data' \| 'other'` | 內容的來源 |
| `response` | `object` | 回應的資訊，包含 `status`、`name`、`type`、`size`、`attachment`（伺服器是否標示為附件）和 `canShow`（瀏覽器能否顯示） |
| `can` | `object` | 可以使用的下載方式，包含 `reissue`（能否不透過網頁重新送出請求）、`resume`（能否續傳）和 `background`（能否在背景下載） |
| `tab` | [`Tab`](browser.md#tab) | 網頁所在的分頁 |

要下載時，用 `ref` 呼叫 [`tasks.create`](tasks.md#taskscreate)。沒有呼叫時，網頁照常打開這個回應。網頁會等待程式的決定，超過 5 秒沒有回答時，App 依照 `on` 的規則處理，代號也會失效。

```js
indium.on('download', async (e) => {
  const { attachment, canShow, type } = e.response;
  if (e.asked || attachment || !canShow || type === 'application/pdf') {
    await indium.tasks.create({ files: [{ ref: e.ref }] });
  }
});
```

### `openApp`

網頁要前往其他網站，或前往其他 App 專用的網址時送出。只有 [`web.openApps`](permissions.md#web) 設為 `event` 時才會送出。

| 屬性 | 型別 | 說明 |
|---|---|---|
| `url` | `string` | 要前往的網址 |
| `tab` | [`Tab`](browser.md#tab) | 網頁所在的分頁 |

處理函式回傳 `true` 時，如果有 App 能處理這個網址，就會跳到那個 App。其他情況都留在網頁裡打開。網頁會等待程式的決定，超過 5 秒沒有回答時不會跳到其他 App。

```js
indium.on('openApp', ({ url }) => url.startsWith('https://maps.apple.com/'));
```

### `sniff`

在網頁裡找到影片或聲音時送出。只會送出 [`web.sniff`](permissions.md#web) 宣告過的種類。

事件的屬性和 [`FoundMedia`](browser.md#foundmedia) 相同，另外加上 `tab`。

```js
indium.on('sniff', async (e) => {
  const found = await e.tab.requests();
  await indium.browser.setBadge('media', found.length);
});
```

### `fullscreen`

影片要進入全螢幕時送出。只有[全螢幕偵測](#browserdetect)開啟時才會送出。影片會暫停，等待程式處理。

| 屬性 | 型別 | 說明 |
|---|---|---|
| `ref` | `string` | 用來建立下載的[代號](types.md#代號) |
| `media` | `'hls' \| 'dash' \| 'video' \| 'audio' \| 'mse'` | 影片的種類 |
| `url` | `string \| null` | 影片的網址。MSE 影片和網頁自己產生的檔案（`blob:`）是 `null` |
| `title` | `string` | 網頁的標題 |
| `response` | `{ type?: string; size?: number }` | 伺服器回應的類型和大小 |
| `duration` | `number \| null` | 影片的長度，單位是秒。直播的數值不準確 |
| `currentTime` | `number \| null` | 目前播放的位置，單位是秒 |
| `tab` | [`Tab`](browser.md#tab) | 網頁所在的分頁 |

用 `ref` 呼叫 `tasks.create`，而且使用者同意時，App 會下載這個影片，影片停在原本的位置。使用者取消，或程式沒有建立任務時，影片進入全螢幕。

種類是 `mse` 時，錄製從目前的位置開始，分頁會[轉移給任務](types.md#分頁)。`options` 可以指定範圍和連續錄製，見 [`builtin/webmse` 的選項](types.md#內建引擎的選項)。

攝影機、視訊通話和 DRM 的影片不會送出這個事件，而是直接進入全螢幕。

```js
indium.on('fullscreen', async (e) => {
  await indium.tasks.create({ files: [{ ref: e.ref, name: `${e.title}.mp4` }] });
});
```

### `mediaSource`

網頁要用 MSE 播放影片時送出。只有[錄製](#browserrecord)開啟時才會送出。

| 屬性 | 型別 | 說明 |
|---|---|---|
| `ref` | `string` | 用來開始錄製的[代號](types.md#代號) |
| `title` | `string` | 網頁的標題 |
| `url` | `string \| null` | 網頁的網址 |
| `tab` | [`Tab`](browser.md#tab) | 網頁所在的分頁 |

用 `ref` 呼叫 `tasks.create` 時開始錄製，分頁會[轉移給任務](types.md#分頁)。影片會等待使用者回答，取消時以原本的方式播放。錄製期間不要讓網頁換頁。

`options` 可以指定範圍和連續錄製，見 [`builtin/webmse` 的選項](types.md#內建引擎的選項)。

```js
indium.on('mediaSource', async (e) => {
  await indium.tasks.create({ name: e.title, files: [{ ref: e.ref }] });
});
```

## 範例

以下的插件在工具列按鈕上顯示網頁裡的圖片數量，使用者按下按鈕時一次下載所有圖片。

{{file examples/pictures/plugin.json}}

{{file examples/pictures/count.js}}

{{file examples/pictures/operation.js}}
