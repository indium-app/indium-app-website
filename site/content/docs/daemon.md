---
title: 守護進程
nav: 守護進程
description: 一支程式做全部：畫面、瀏覽器、每個任務。
---
# 守護進程

| 你拿到 | 你給 |
|---|---|
| [UI](ui.md) 和 [Task](engine.md) 拿到的全部 | UI 和 Task 給的全部 |
| 啟動時，App 記著的任務 | |

| | |
|---|---|
| 宣告 | `type: "daemon"` 和 [`runtime`](manifest.md#runtime) |
| runtime | [`js`](js.md)、[`wasm`](wasm.md)、[`linux`](linux.md) |
| 可以用 | 全部 |

用在很多任務要共用東西時，例如一個連線、一份節點清單，或本來就是一支服務的程式。其他時候用 [Task](engine.md)。

沒有分區，連結、畫面、任務都送給同一支程式：

| App 呼叫 | 寫在 |
|---|---|
| `onAdd`、`onStart`、… | [Task](engine.md)，每個事件多一個 `task` |
| `onRequest`、`indium.on` | [UI](ui.md)、[瀏覽器](browser.md) |
| `onTasks` | [下面](#daemonontasks) |

{{summary}}

## 生命週期

這些時候才跑，都沒有就在 30 秒後結束：

- 有任務在跑；
- 畫面或分頁開著；
- 正在回答請求，或在等使用者回答。

App 進背景時也會結束，有 2 秒收尾。子任務會繼續，回到前景再啟動。

啟動後依序呼叫：

1. [`onTasks`](#daemonontasks)；
2. 每個要繼續的任務各一次 [`onStart`](engine.md#engineonstart)。

[`onAdd`](engine.md#engineonadd) 問的也是這支程式，查到的東西可以留給 `onStart`。

處理函式要很快結束，長的工作讓它在背後跑。

## `daemon.onTasks()`

```ts
indium.daemon.onTasks(fn: (tasks: { task, title, state, descriptor, saved }[]) => void): void
```

{{called daemon.tasks}}

啟動後的第一件事：App 記著的任務。`task` 是任務的 id。

## `task()`

```ts
indium.task(id: string): TaskScope
```

一個任務的函式。WASM 和 Linux 沒有它，直接把 `task` 當參數。

| 屬性 | |
|---|---|
| `id` | |
| `stages()`、`progress()`、`fields()`、`files()`、`state()`、`save()`、`setFileName()` | [回報](report.md) |
| `create()` | [子任務](subtasks.md) |
| `ffmpeg()`、`ffprobe()` | [FFmpeg](media.md) |
| `web`、`prompt` | [背景網頁](web.md)、[提問](prompt.md) |
| `fs` | 任務的[資料夾](files.md) |
| `fetch()`、`net` | 照任務的防火牆[連線](network.md) |

## 任務的防火牆

一支程式服務全部的任務，App 分不出哪條連線是誰的，所以由程式遵守：

- `runtime.parameters` 一定要有 `firewall`，沒有就不能安裝。
- `indium.task(id)` 的 `fetch`、`net`、`create`、`ffmpeg` 自動照任務的規則。
- 直接用 `fetch`、`indium.net` 只照插件的規則，留給不屬於任何任務的連線。

規則在 [`start.descriptor.firewall`](types.md#taskdescriptor)。上架審查會看這一點。

## 範例

{{file examples/inbox/plugin.json}}

{{file examples/inbox/daemon.js}}

{{file examples/inbox/ui/index.html}}
