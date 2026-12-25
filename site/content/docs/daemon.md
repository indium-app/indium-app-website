---
title: indium.daemon
nav: `indium.daemon`
description: 一支程式管理插件全部的任務。
---
# `indium.daemon`

| | |
|---|---|
| 可用 | 守護進程 |
| 宣告 | `type: "daemon"` 和 [`runtime`](manifest.md#runtime) |
| 環境 | JS、[WASM](wasm.md)、[Linux](linux.md) |

守護進程沒有分區，連結、畫面、任務都送給同一支程式。

{{summary}}

## 生命週期

有任務在跑、畫面或分頁開著、正在回答請求、或在等使用者回答的時候才跑，都沒有就在 30 秒後結束。App 進背景時也會結束，有 2 秒收尾；子任務會繼續，回到前景再啟動。

啟動後依序呼叫：

1. [`onTasks`](#ontasks)；
2. 每個要繼續的任務各一次 [`onStart`](engine.md#onstart)。

[`onAdd`](engine.md#onadd) 問的也是這支程式，查到的東西可以留給 `onStart`。

[`indium.engine`](engine.md) 的處理函式要很快結束，長的工作讓它在背後跑。

## `onTasks()`

```ts
indium.daemon.onTasks(fn: (tasks: { task, title, state, descriptor, saved }[]) => void): void
```

啟動後的第一件事：Indium 記著的任務。`task` 是任務的 id。

## `task()`

```ts
indium.task(id: string): TaskScope
```

一個任務的函式。

| 屬性 | |
|---|---|
| `id` | |
| `progress()`、`files()`、`state()`、`save()`、`setFileName()` | [回報](report.md) |
| `create()` | [子任務](subtasks.md) |
| `ffmpeg()`、`ffprobe()` | [FFmpeg](media.md) |
| `web`、`prompt` | [網頁](web.md)、[提問](prompt.md) |
| `fs` | 任務的資料夾 |
| `fetch()`、`net` | 照任務的防火牆[連線](fetch.md)，[底層的](net.md)也是 |

## 任務的防火牆

一支程式服務全部的任務，Indium 分不出哪條連線是誰的，所以由程式遵守：

- `runtime.parameters` 一定要有 `firewall`，沒有就不能安裝。
- `indium.task(id)` 的 `fetch`、`net`、`create`、`ffmpeg` 自動照任務的規則。
- 直接用 `fetch`、`indium.net` 只照插件的規則，留給不屬於任何任務的連線。

規則在 [`start.descriptor.firewall`](types.md#taskdescriptor)。上架審查會看這一點。

## 範例

{{file examples/inbox/plugin.json}}

{{file examples/inbox/daemon.js}}

{{file examples/inbox/ui/index.html}}
