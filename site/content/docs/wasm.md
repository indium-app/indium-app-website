---
title: WASM
nav: WASM
description: WebAssembly 寫的 Task：匯入的函式、收到的訊息、送出的要求。
---
# WASM

| | |
|---|---|
| 可用 | Task |
| 宣告 | `engine.env: "wasm"` |
| 格式 | WASI preview 1。Go：`GOOS=wasip1 GOARCH=wasm`；Rust：`wasm32-wasip1` |
| 檔案 | 任務資料夾掛在 `/task`。`add` 時沒有 |
| 連線 | 不能自己連，用[子任務](#create) |
| 記憶體 | 1 GB |
| 紀錄 | stdout、stderr |

```json
"engine": {
  "env": "wasm",
  "entry": "unpack.wasm",
  "permissions": { "network": ["files.example.com"] }
}
```

iOS 上是直譯執行，比電腦慢很多。任務還沒完成就結束的模組，任務會失敗；只在等子任務時，抓完會再啟動。回報 `completed` 或 `failed` 之後要自己結束。

Go 可以直接複製 `Samples/indium-plugin-unpack/indium.go`，以下都包好了。

## 匯入的函式

模組 `indium`。參數和回傳值都是 `i32`，訊息是 UTF-8 的 JSON。`buf`、`cap` 是緩衝區和大小，回傳值是訊息的長度。

| 函式 | |
|---|---|
| `next(buf, cap)` | 等下一則訊息 |
| `poll(buf, cap)` | 不等，沒有訊息是 0 |
| `call(req, reqLen, buf, cap)` | 送一個要求，答案寫進 `buf`。失敗是 `{ "error": "…" }` |
| `result(buf, cap)` | 長度大於 `cap` 時什麼都沒寫，用大一點的緩衝區再拿一次 |

```go
for {
	m := Next()
	switch m.Type {
	case "call": // m.Method == "add"：照原樣收就 Reply(m.ID, true)，然後 return
	case "start": // m.Children 裡已經完成的直接處理，沒有才 Create(m.Descriptor.Requests[0], "input")
	case "child": // m.Event == "finished": 讀 /task/input，寫結果，Files(...)，Completed()，然後 return
	case "stop":
		return
	}
}
```

## 收到的訊息

不認得的請略過。

| `type` | 內容 |
|---|---|
| `call` | `id`、`method`：`add`、`params`：[`onAdd`](engine.md#onadd) 的 `request`、`options`，加上 `settings`、`languages`、`language`、`texts`。用 [`reply`](#reply) 回答，**一定要回答**，之後就結束 |
| `start` | [`StartEvent`](engine.md#onstart)，加上 `settings`、`languages`、`language`、`texts` |
| `update` | [`onUpdate`](engine.md#onupdate) |
| `priority` | [`onPriority`](engine.md#onpriority) |
| `stop` | [`onStop`](engine.md#onstop) |
| `child` | [`onChild`](engine.md#onchild)，種類在 `event` |
| `page` | [`PageEvent`](web.md#pageevent)，種類在 `event` |
| `settings` | [`settings`、`changed`](events.md#settings) |
| `answer` | `web`、`handle`、`prompt` 的答案：`id`、`result` 或 `error` |
| `ffmpeg` | `id`，`event` 是 `progress`、`finished`、`failed` |

## 送出的要求

名稱在 `op`。

| `op` | 其他屬性 | 答案 |
|---|---|---|
| `progress`、`files`、`state`、`save`、`setFileName` | [回報](report.md)的屬性 | |
| `log` | `level`、`message` | |
| [`reply`](#reply) | `id`，`result` 或 `error` | |
| [`create`](#create) | [`SubtaskOptions`](subtasks.md#create) | `id` |
| `child` | `id`、`action`：`pause`、`resume`、`remove` | |
| [`ffmpeg`](#ffmpeg)、`ffmpegStop`、`ffprobe` | `args`，或 `id` | 見下面 |
| [`web`](#web)、[`handle`](#handle)、[`prompt`](#prompt) | 見下面 | `id`，做完送 `answer` |

```json
{ "op": "progress", "received": 1200, "expected": 5000, "phase": "解壓縮" }
{ "op": "files", "files": [ { "path": "a.txt", "size": 10, "received": 10 } ] }
{ "op": "state", "state": "completed" }
{ "op": "state", "failed": "壓縮檔壞了" }
{ "op": "save", "value": { "step": 3 } }
{ "op": "setFileName", "name": "照片" }
{ "op": "log", "level": "info", "message": "…" }
```

### `reply`

回答 `call`。`result` 是 [`onAdd`](engine.md#onadd) 的回傳值，`error` 照原文顯示。要登入、要設定寫成 `needs`。

```json
{ "op": "reply", "id": 1, "result": true }
{ "op": "reply", "id": 1, "result": { "name": "相簿", "files": [ { "name": "1.jpg", "request": "https://…" } ] } }
{ "op": "reply", "id": 1, "result": { "needs": "login", "account": "site", "message": "…" } }
{ "op": "reply", "id": 1, "error": "找不到相簿" }
```

### `create`

```json
{ "op": "create", "files": [ { "name": "input", "request": { "url": "https://…" } } ] }
{ "op": "child", "id": "…", "action": "pause" }
```

網頁給的[代號](types.md#代號)寫成 `"request": { "url": "indium-ref:代號" }`，要在 10 秒內交出去。

### `ffmpeg`

馬上回 `id`，之後送 `ffmpeg` 訊息。`ffprobe` 做完才回。檔名從任務資料夾算起。

```json
{ "op": "ffmpeg", "args": ["-i", "a.ts", "-c", "copy", "a.mp4"] }
{ "op": "ffmpegStop", "id": "…" }
{ "op": "ffprobe", "args": ["-show_streams", "a.mp4"] }
```

### `web`

| `action` | 其他屬性 | 答案 |
|---|---|---|
| `open` | [`OpenOptions`](web.md#open) | [`Page`](web.md#page) 的屬性 |
| `pages` | | 全部的網頁 |

```json
{ "op": "web", "action": "open", "url": "https://locker.example/f/1" }
```

### `handle`

對一個[代號](types.md#代號)呼叫它的方法：網頁的 `id`，或檔案的 `handle`。

| | `method` | 其他屬性 |
|---|---|---|
| [檔案](types.md#pickedfile) | `read` | `offset`、`length`。答案是 base64 |
| | `save` | `path` |
| [網頁](web.md#page) | `navigate` | `url`、`until`、`timeout` |
| | `evaluate` | `body`、`arg` |
| | `addScript` | `source`、`runAt` |
| | `record` | `kind`、`on` |
| | `state`、`back`、`forward`、`reload`、`stop`、`close` | |

檔案在 `request.file` 和 `start.file` 是 `{ handle, name, size, type }`。

```json
{ "op": "handle", "handle": "f_1a2b3c4d", "method": "read", "offset": 0, "length": 65536 }
{ "op": "handle", "handle": "…", "method": "evaluate", "body": "return document.title" }
```

### `prompt`

| `action` | 其他屬性 | 答案 |
|---|---|---|
| `ask` | `kind`：`form`、`files`、`web`、`page`，和[提問](prompt.md)的屬性 | `{ id, value }`，`files` 的是勾選的位置（從 0 算）；`web` 是 `{ id, page }`，之前答過的是 `{ id, value }`；取消是 `null` |
| `closed` | `id` | 使用者關掉網站時 |
| `end` | `id`、`value` | 看完網站，關掉它 |

```json
{ "op": "prompt", "action": "ask", "kind": "form", "title": "密碼", "fields": [ { "name": "password", "title": "密碼", "type": "secret" } ] }
{ "op": "prompt", "action": "ask", "kind": "files", "files": [ { "name": "a.mkv", "size": 1000 }, { "name": "b.mkv" } ] }
```

上架時別人要能編出一模一樣的檔案，見[要編譯的插件](publish.md#要編譯的插件)。
