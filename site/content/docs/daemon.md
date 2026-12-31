---
title: 守護進程
nav: 守護進程
description: 取代 UI 和 Task 的另一種寫法，由一支程式負責整個插件。
---
# 守護進程

守護進程是 [UI](ui.md) 和 [Task](engine.md) 之外的另一種寫法。一般的插件由 UI 和每個任務各自執行一份程式，守護進程則由同一支程式處理畫面、瀏覽器和所有的任務。

這種寫法適合多個任務需要共用資源的情況，例如共用一個連線或一份節點清單，也適合本來就以服務形式執行的程式。其他情況建議使用 Task，因為每個任務獨立執行，寫法比較簡單。

| 項目 | 內容 |
|---|---|
| 宣告 | `type: "daemon"` 和 [`runtime`](manifest.md#runtime) |
| runtime | [`js`](js.md)、[`wasm`](wasm.md)、[`linux`](linux.md) |
| 可用的功能 | 所有功能 |

守護進程會收到 UI 和 Task 收到的所有呼叫，另外在啟動時收到 App 記錄的任務清單：

| App 呼叫的函式 | 說明的位置 |
|---|---|
| `onAdd`、`onStart` 等 | [Task](engine.md)。每個事件多一個 `task` 屬性 |
| `onRequest`、`indium.on` | [UI](ui.md)、[瀏覽器](browser.md) |
| `onTasks` | [本頁](#daemonontasks) |

{{summary}}

## 生命週期

守護進程只在需要時執行。以下的條件都不成立時，程式會在 30 秒後結束：

- 有任務正在執行；
- 插件的頁面或瀏覽器的分頁開著；
- 正在處理請求，或正在等待使用者回答。

App 進入背景時，守護進程也會結束，並有 2 秒的時間收尾。子任務會繼續下載，App 回到前景後再啟動守護進程。

程式啟動後，App 依序呼叫以下的函式：

1. [`onTasks`](#daemonontasks)。
2. 對每個要繼續的任務各呼叫一次 [`onStart`](engine.md#engineonstart)。

[`onAdd`](engine.md#engineonadd) 也由同一支程式處理，因此解析時取得的資料可以留給 `onStart` 使用。

處理函式應該盡快結束。需要較長時間的工作，應該在函式結束後繼續在背景執行。

## `daemon.onTasks()`

```ts
indium.daemon.onTasks(fn: (tasks: { task, title, state, descriptor, saved }[]) => void): void
```

{{called daemon.tasks}}

註冊接收任務清單的函式。這是程式啟動後第一個被呼叫的函式，內容是 App 記錄的所有任務。`task` 是任務的 id。

## `task()`

```ts
indium.task(id: string): TaskScope
```

取得一個任務專用的函式。Task 裡直接呼叫的函式，在守護進程裡要透過這個物件呼叫，讓 App 知道對象是哪個任務。WASM 和 Linux 沒有這個函式，而是把 `task` 當成參數傳入。

| 屬性 | 說明 |
|---|---|
| `id` | 任務的 id |
| `stages()`、`progress()`、`fields()`、`files()`、`state()`、`save()`、`setFileName()` | [回報](report.md) |
| `create()` | 建立[子任務](subtasks.md) |
| `ffmpeg()`、`ffprobe()` | [FFmpeg](media.md) |
| `web`、`prompt` | [背景網頁](web.md)和[提問](prompt.md) |
| `fs` | 任務的[資料夾](files.md) |
| `fetch()`、`net` | 依照任務的防火牆規則[連線](network.md) |

## 任務的防火牆

使用者可以替每個任務設定防火牆規則。守護進程用一支程式服務所有的任務，App 無法判斷一條連線屬於哪個任務，所以任務的規則必須由程式自己遵守：

- `runtime.parameters` 必須包含 `firewall`，否則插件不能安裝。
- `indium.task(id)` 的 `fetch`、`net`、`create`、`ffmpeg` 會自動套用該任務的規則。
- 直接使用的 `fetch` 和 `indium.net` 只套用插件的規則，應該只用在不屬於任何任務的連線。

任務的規則在 [`start.descriptor.firewall`](types.md#taskdescriptor)。上架審查時會檢查插件是否遵守。

## 範例

以下的插件把使用者加入的每個連結放進同一個資料夾任務，使用者只需要確認一次。

{{file examples/inbox/plugin.json}}

{{file examples/inbox/daemon.js}}

{{file examples/inbox/ui/index.html}}
