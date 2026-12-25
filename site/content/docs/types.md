---
title: 型別
nav: 型別
description: 檔案、請求、任務的內容、使用者選的檔案、引擎，和代號。
---
# 型別

{{summary}}

## `FileSpec`

要下載的檔案。用在 [`onAdd`](engine.md#onadd)、[`tasks.create`](tasks.md#create)、[`indium.create`](subtasks.md#create)。

可以只寫網址，或寫成物件：

| 屬性 | 型別 | |
|---|---|---|
| `request` | `string \| RequestSpec` | 網址或[請求](#requestspec)。也可以寫 `url` |
| `ref` | `string` | [代號](#代號)，代替 `request` |
| `webview` | [`Tab`](browser.md#tab) | [分頁](#分頁)，代替 `request`。只有 `tasks.create` 可以用 |
| `name` | `string?` | 檔名。不寫由網址或伺服器決定 |
| `path` | `string?` | 子資料夾 |
| `size` | `number?` | 位元組 |
| `labels` | `object?` | 自己的資料，值是字串。在 [`descriptor.requests`](#taskdescriptor) 拿回來 |

```js
{ name: '01.jpg', path: '第一章', size: 73400320, request: { url: 'https://cdn.example/1.jpg', headers: { Referer: 'https://photos.example/' } } }
```

## `RequestSpec`

一個 HTTP 請求。

| 屬性 | 型別 | |
|---|---|---|
| `url` | `string` | 在 `onAdd` 裡，相對的網址接在使用者貼的後面 |
| `method` | `string?` | |
| `headers` | `object?` | |
| `body` | `string?` | |
| `cookies` | `'jar'?` | 帶上這個插件的[登入](accounts.md) |
| `proxy` | `string?` | `http://`、`https://`、`socks4a://`、`socks5h://`，帳號密碼寫在網址裡；`none` 是不用代理。SOCKS 的網域由代理查 |
| `fingerprint` | `string?` | 連線方式裝成 `chrome`、`safari`、`firefox`、`edge` |
| `skipVerify` | `boolean?` | 不檢查憑證 |

## `TaskDescriptor`

任務要下載什麼。在 [`start.descriptor`](engine.md#onstart)。

| 屬性 | 型別 | |
|---|---|---|
| `requests` | [`RequestSpec[]`](#requestspec) | 每個檔案的請求，順序和 [`start.files`](engine.md#onstart) 一樣，加上檔案的 `labels` |
| `input` | `string?` | 使用者貼的連結，或選的檔名 |
| `name` | `string?` | 建議的名稱 |
| `options` | `object` | [`newTask`、`taskOptions`](settings.md#位置) 的值 |
| `settings` | `object` | 建立任務時的設定 |
| `firewall` | [`FirewallRules[]`](permissions.md#防火牆)`?` | 任務的防火牆，每一份都要放行 |

## `PickedFile`

使用者選的檔案，是一種 [handle](handle.md)。是 Indium 複製的一份，任務完成或刪除時才刪掉。[`parameters`](manifest.md#parameters) 要有 `file`。

在 JS 裡就是瀏覽器的 [`File`](https://developer.mozilla.org/docs/Web/API/File)，`slice()`、`stream()`、`text()`、放進 `FormData` 都可以，要用時才讀。大檔案用 `slice()` 或 `stream()`，或[掛載](fs.md#mount)。

| 屬性 | 型別 | |
|---|---|---|
| `kind`、`id` | `string` | `kind` 是 `file` |
| `name` | `string` | 檔名 |
| `size` | `number` | 位元組 |
| `type` | `string \| null` | MIME 類型 |
| `read(offset, length)` | `(number, number) => Promise<Uint8Array>` | 讀一段，一次最多 16 MB。到結尾時比較短，超過結尾是空的 |
| `save(path)` | `(string) => Promise<void>` | 複製到任務資料夾。[`onAdd`](engine.md#onadd) 裡不能用 |

```js
indium.engine.onAdd(async ({ file }) => {
  const text = await file.text();
  return { name: file.name, files: text.split('\n').filter(Boolean) };
});
```

## 引擎

| 引擎 | 下載 | 背景 |
|---|---|---|
| `auto` | 由 Indium 選：[`accepts`](manifest.md#accepts) 最精確的優先，一樣時選能在背景下載的 | |
| `builtin/http` | 一般的檔案，可以好幾個 | 會繼續 |
| `builtin/hls` | `.m3u8` 和 `.mpd`，存成 MP4 | 會繼續 |
| `builtin/libcurl` | 有 `proxy`、`fingerprint` 或 `skipVerify` 的請求，可以好幾個 | |
| `builtin/libtorrent`、`builtin/ed2k` | BT；ed2k，可以好幾個。只有完整版有 | |
| `builtin/webmse` | 網頁用 MSE 播放的影片。只收 [`fullscreen`](events.md#fullscreen) 和 [`mediaSource`](events.md#mediasource) 的 `ref`，不用寫 `engine` | |
| `self` | 插件自己的 [Task](engine.md) | |
| 插件的 id | 那個插件的 Task。要宣告 [`engines`](permissions.md)，登入不會交過去 | |

### 內建引擎的選項

寫在 [`tasks.create`](tasks.md#create) 或 [`indium.create`](subtasks.md#create) 的 `options`。沒列出的引擎沒有選項。

`builtin/webmse`：

| 選項 | 型別 | 預設 | |
|---|---|---|---|
| `from` | `number \| string` | 自動 | 開始，秒或 `'1:02:03'`。自動：兩小時以內從頭；更長的，從目前位置前 10 分鐘 |
| `to` | `number \| string` | 播完 | 結束 |
| `next` | `number \| string` | `4` | 播完後等幾秒，網頁接著播的也下載。`0` 不等，`-1` 或 `'inf'` 一直等 |

範圍只用在一分鐘以上的影片，不用在廣告。網站給不了那麼前面的，就從它給得出的最早的地方開始；直播寫 `0` 就是這樣。

`builtin/hls`：

| 選項 | 型別 | 預設 | |
|---|---|---|---|
| `height` | `number` | 最高 | 畫面高度的上限，例如 `720`。每種都超過時用最低的 |

`builtin/libtorrent`：

| 選項 | 型別 | 預設 | |
|---|---|---|---|
| `downloadLimit`、`uploadLimit` | `number` | `0` | KB/s，`0` 不限 |
| `sequential` | `boolean` | `false` | 照順序下載 |
| `seeding` | `'default' \| 'on' \| 'off'` | `'default'`；子任務是 `'off'` | 完成後做種。`'default'` 照設定 |
| `trackers` | `string` | | 多加的 tracker，用空白、逗號或換行分開，最多 50 個 |

## 代號

瀏覽器和網頁找到的東西用 `ref` 交給程式。它代表那個請求本身，連同 cookie 和 Referer，程式看不到內容，交回去就能下載。

| 來源 | 有效 |
|---|---|
| [`download`](events.md#download)、[`fullscreen`](events.md#fullscreen)、[`mediaSource`](events.md#mediasource) 事件 | 一次，處理函式結束前；`download` 是 5 秒內 |
| [`sniff`](events.md#sniff) 事件、[`Tab.requests()`](browser.md#tab) | 分頁關掉前 |
| [`PageEvent`](web.md#pageevent) | 一次，處理函式結束前 |

網頁自己做的檔案（`blob:`、表單的回應）只有代號拿得到，要自己一個任務。

## 分頁

把[分頁](browser.md#tab)交給自己的 Task：

```js
await indium.tasks.create({ name: tab.title, files: [{ webview: tab }], engine: 'self' });
```

- 分頁只有一個，只能轉移，不能複製。使用者確認後就是任務的，使用者看不到它，任務結束時跟著關。
- UI 收到 [`tabTransferred`](events.md#tabtransferred)，之後還能 `evaluate`、`navigate`，不能 `close`、`activate`，也不能再交出去。
- Task 在 [`start.pages`](engine.md#onstart) 拿到它，`given` 是 `true`。暫停時留著；App 重開後就沒有了。
- Task 的 [`parameters`](manifest.md#parameters) 要有 `webview`。
