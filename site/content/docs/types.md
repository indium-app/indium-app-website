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

使用者選的檔案。是 Indium 複製的一份，任務完成或刪除時才刪掉。[`parameters`](manifest.md#parameters) 要有 `file`。

| 屬性 | 型別 | |
|---|---|---|
| `name` | `string` | 檔名 |
| `size` | `number` | 位元組 |
| `type` | `string \| null` | MIME 類型 |
| `read(offset, length)` | `(number, number) => Promise<Uint8Array>` | 讀一段，一次最多 16 MB。到結尾時比較短，超過結尾是空的 |
| `save(path)` | `(string) => Promise<void>` | 複製到任務資料夾。[`onAdd`](engine.md#onadd) 裡不能用 |

```js
indium.engine.onAdd(async ({ file }) => {
  const text = new TextDecoder().decode(await file.read(0, file.size));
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
| `self` | 插件自己的 [Task](engine.md) | |
| 插件的 id | 那個插件的 Task。要宣告 [`engines`](permissions.md)，登入不會交過去 | |

## 代號

瀏覽器和網頁找到的東西用 `ref` 交給程式。它代表那個請求本身，連同 cookie 和 Referer，程式看不到內容，交回去就能下載。

| 來源 | 有效 |
|---|---|
| [`download`](events.md#download)、[`mediaSource`](events.md#mediasource) 事件 | 一次，處理函式結束前；`download` 是 5 秒內 |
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
