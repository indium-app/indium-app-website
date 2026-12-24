---
title: Linux
nav: Linux
description: Linux 程式寫的守護進程：環境變數、通訊格式、防火牆。
---
# Linux

| | |
|---|---|
| 可用 | [守護進程](daemon.md) |
| 宣告 | [`runtime.env: "linux"`](manifest.md#runtime) |
| 程式 | `linux/arm64`。Go：`CGO_ENABLED=0 GOOS=linux GOARCH=arm64` |
| 背景 | App 要開著 |

Indium 在 App 裡模擬 arm64 的 Linux，每個插件一個容器。比 JS 和 WASM 慢。

```json
"type": "daemon",
"runtime": {
  "env": "linux",
  "accepts": { "schemes": ["mfetch"] },
  "image": "alpine:3.22.8",
  "overlay": "overlay.zip",
  "init": "/opt/my-tool/daemon",
  "args": [],
  "port": 7310,
  "ui": { "serve": "runtime", "start": "/" },
  "parameters": ["firewall"],
  "permissions": { "network": ["*"], "sockets": ["tcp"] }
}
```

完整的例子是 `Samples/indium-plugin-linux-fetch`。

## 環境變數

| | |
|---|---|
| `INDIUM_PORT` | 要聽的埠，就是 `runtime.port` |
| `INDIUM_TOKEN` | 確認對方是 Indium 的密碼 |
| `INDIUM_DATA` | `/indium/data`，插件的資料夾，會留著 |
| `INDIUM_TASKS` | `/indium/tasks`，在跑的任務各有一個 `<任務 id>` 資料夾 |

其他地方寫的東西留到插件更新為止。

## 連線

聽 `127.0.0.1:$INDIUM_PORT`，60 秒內要接受連線。每行一個 JSON，一行最多 32 MB。

- 埠和整台裝置共用：別的 App 也連得到，所以一定要檢查 `token`；別的插件用同一個埠會衝突，請挑少見的。
- 要結束時斷線，同時送 `SIGTERM`，5 秒後強制結束。App 進背景時，`stop` 之後馬上斷線。

## 收到的訊息

| `type` | 內容 |
|---|---|
| `hello` | 第一行：`token`、`languages`、`language`、`texts`。**`token` 和 `INDIUM_TOKEN` 不同就斷線** |
| `settings` | [`settings`、`changed`](events.md#settings)。`hello` 之後送一次，使用者存設定時再送 |
| `tasks` | `tasks`，和 [`onTasks`](daemon.md#ontasks) 一樣 |
| `event` | `event`：`start`、`update`、`priority`、`stop`、`child`、`page`。`payload` 和 [`indium.engine`](engine.md) 的一樣；`start` 多了 `folder`（任務資料夾）和 `mark`，`update` 沒有 `files` |
| `call` | `id`、`method`、`params`。`add` 是 [`onAdd`](engine.md#onadd)：`request`、`options`；`request` 是 [`onRequest`](operation.md#onrequest)。都要用 `reply` 回答 |
| `reply` | `call` 的答案：`id`，`result` 或 `error` |

## 送出的訊息

| `type` | 其他屬性 |
|---|---|
| `op` | `op`：[回報](report.md)的名稱；`args`：它的屬性，加上 `task` |
| `reply` | `id`，`result` 或 `error` |
| `call` | `id`；`method`：`create`、`child`、`web`、`handle`、`prompt`；`params`：和 [WASM 的要求](wasm.md#送出的要求)一樣，加上 `task`。`add` 時沒有 `task` |
| `log` | `level`、`message` |

沒有 [`indium.tasks`](tasks.md)。

```json
{ "type": "op", "op": "progress", "args": { "task": "…", "received": 10, "expected": 100 } }
{ "type": "op", "op": "state", "args": { "task": "…", "state": "completed" } }
{ "type": "reply", "id": 1, "result": { "files": [ { "name": "a.iso", "size": 100 } ] } }
{ "type": "reply", "id": 1, "result": true }
{ "type": "reply", "id": 2, "error": "找不到檔案" }
{ "type": "call", "id": 7, "method": "create", "params": { "task": "…", "files": [ { "name": "a.iso", "request": "https://…" } ] } }
{ "type": "call", "id": 8, "method": "handle", "params": { "task": "…", "handle": "f_1a2b3c4d", "method": "read", "offset": 0, "length": 65536 } }
{ "type": "log", "level": "info", "message": "…" }
```

## 防火牆

- 容器裡自己連自己都可以。其他的要宣告 `sockets`：`tcp`、`udp`；要讓別的裝置連進來，還要 `listen`。
- 被擋的網域查不到，被擋的位址連線時得到 `EPERM`。
- [任務的防火牆](daemon.md#任務的防火牆)由程式遵守：替任務開的每個 socket，連線前標上 `start` 給的 `mark`，Indium 就照那個任務的規則擋。做不到的要自己照 `descriptor.firewall` 擋。

```c
setsockopt(fd, SOL_SOCKET, SO_MARK, &mark, sizeof mark);
```

## 授權

程式是獨立的，可以用任何授權。插件包裡別人的 GPL 程式，照它的授權提供原始碼。
