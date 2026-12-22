---
title: Linux 程式
description: 把一個 arm64 的 Linux 程式放進插件，Indium 在自己的容器裡跑它，用本機連線溝通。
---
# Linux 程式

守護進程也可以是一個真的 Linux 程式。Indium 在 App 裡模擬一個 arm64 的 Linux，讓它在自己的容器裡跑。

適合把現成的工具包進來。它是模擬的，所以比較慢，而且 **App 要開著才會跑**；能用 [JS](engine.md) 或 [WASM](wasm.md) 做的就不要用它。

```json
"type": "daemon",
"accepts": { "schemes": ["mfetch"] },
"runtime": {
  "env": "linux",
  "image": "alpine:3.22.8",
  "overlay": "overlay.zip",
  "init": "/opt/my-tool/daemon",
  "args": [],
  "port": 7310,
  "ui": { "serve": "runtime", "start": "/" },
  "permissions": { "network": ["*"], "sockets": ["tcp"] }
}
```

| 欄位 | 說明 |
|---|---|
| `image` | 基底映像。目前只有 `alpine:3.22.8`，第一次用到時下載（約 4 MB） |
| `overlay` | 插件包裡的 zip、tar 或 tar.gz，蓋在映像上面。你的程式放在這裡，記得給執行權限 |
| `init`、`args` | 要跑的程式和參數，以 root 執行 |
| `port` | 你的程式聽的埠，只在容器裡看得到 |
| `ui` | `serve: "runtime"` 表示畫面也由你的程式回答 |

程式要是 `linux/arm64`，靜態連結最省事。Go 用 `CGO_ENABLED=0 GOOS=linux GOARCH=arm64`。

## 環境

| 路徑或變數 | 內容 |
|---|---|
| `INDIUM_PORT`、`INDIUM_TOKEN` | 要聽的埠，和確認對方是 Indium 的密碼 |
| `INDIUM_DATA`（`/indium/data`） | 插件自己的資料夾，會留著 |
| `INDIUM_TASKS`（`/indium/tasks`） | 每個在跑的任務是裡面的 `<任務 id>` 資料夾，檔案寫在這裡 |

其他寫進容器的東西，會留到插件更新為止。

## 溝通

你的程式聽 `127.0.0.1:$INDIUM_PORT`，60 秒內要準備好。Indium 連上來，每行一個 JSON：

1. 第一行是 `{ "type": "hello", "token": "…" }`。**`token` 和 `INDIUM_TOKEN` 不一樣就斷線。**
2. 之後 Indium 送來：

   | `type` | 內容 |
   |---|---|
   | `tasks` | `tasks`：已經有的任務 |
   | `event` | `event` 是 `start`、`update`、`stop` 或 `transfer`，`payload` 是內容，和 [JS 引擎](engine.md#事件)一樣多一個 `task`；`start` 還有 `folder` |
   | `call` | `id`、`method`、`params`，要用同一個 `id` 回答。`add` 是新的連結（`params.input`、`params.options`）；`request` 是畫面的請求 |

3. 你的程式送出：

   ```json
   { "type": "reply", "id": 1, "result": { "name": "…", "files": [ { "name": "a.iso", "size": 100 } ] } }
   { "type": "reply", "id": 2, "error": "找不到檔案" }
   { "type": "op", "op": "progress", "args": { "task": "…", "received": 10, "expected": 100 } }
   { "type": "op", "op": "files", "args": { "task": "…", "files": [ { "path": "a.iso", "size": 100, "received": 100 } ] } }
   { "type": "op", "op": "state", "args": { "task": "…", "state": "completed" } }
   { "type": "log", "level": "info", "message": "…" }
   ```

`Samples/indium-plugin-linux-fetch` 是完整的 Go 範例，大約 500 行。

## 防火牆

- 容器裡自己連自己（127.0.0.1）都可以。
- 連到外面要 `network` 有 `"*"`，而且 `sockets` 有 `tcp` 或 `udp`。這裡看不到網域名稱，所以**不能只開放某幾個網站**，審查會比較嚴。
- 要讓別的裝置連進來，`sockets` 還要有 `listen`。
- 送往 5353（mDNS）的封包會擋下來。完整版可以在設定關掉這條。

程式和 GPL 的關係：你的程式是獨立的，用什麼授權都可以。但插件包裡如果有別人的 GPL 程式，還是要照它的授權提供原始碼。
