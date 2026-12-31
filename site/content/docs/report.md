---
title: 回報
nav: 回報
description: 向 App 回報任務的進度、檔案和狀態，以及保存下次繼續所需的內容。
---
# 回報

App 不會自行判斷插件的下載進行到哪裡，任務顯示的進度、檔案和狀態都來自程式的回報。程式也用回報的函式保存進度，讓任務中斷後可以繼續。

| 項目 | 內容 |
|---|---|
| 可用的程式 | Task。守護進程使用 [`indium.task(id)`](daemon.md#task) 的同名函式 |

這些函式都是同步的，沒有回傳值。

{{summary}}

## `stages()`

```ts
indium.stages(stages: { id: string; title: string; weight?: number }[]): void
```

{{call report.stages}}

把任務分成幾個階段，例如先下載再轉檔。App 會顯示目前階段的名稱和進度。即時動態這類只有一條進度的地方，會依照 `weight` 計算整體的進度。

- 沒有呼叫這個函式時，任務只有一個階段。
- 可以隨時再次呼叫，以新的階段取代原本的階段。
- `weight` 是階段的份量，和其他階段相比較。省略時是 `1`。

```js
indium.stages([{ id: 'download', title: '下載中', weight: 80 }, { id: 'convert', title: '轉檔中', weight: 20 }]);
indium.progress({ stage: 'convert', fraction: 0.3 });  // 這個階段是 30%，整體是 86%
```

## `progress()`

```ts
indium.progress(progress: Progress): void
```

{{call report.progress}}

回報進度。任務分成階段時，回報的是其中一個階段的進度。

| 屬性 | 型別 | 說明 |
|---|---|---|
| `stage` | `string` | 階段的 `id`，省略時是目前的階段 |
| `received` | `number` | 已經收到的位元組數 |
| `expected` | `number` | 全部的位元組數 |
| `fraction` | `number` | 以 0 到 1 表示的進度，用在不以位元組計算的工作 |
| `rate`、`uploadRate` | `number` | 下載和上傳的速度，單位是每秒的位元組數 |
| `phase` | `string` | 目前工作的說明文字 |
| `info` | `object` | [`taskInfo`](settings.md#位置) 欄位的值，每次都要提供全部的欄位 |

```js
indium.progress({ received: 1200, expected: 5000, phase: '第 3 段', info: { peers: 3 } });
```

## `fields()`

```ts
indium.fields(fields: { [name: string]: { value?: any; enabled?: boolean; shown?: boolean; title?: string } }): void
```

{{call report.fields}}

更改任務詳細頁上 [`taskOptions`](settings.md#位置) 欄位的狀態，包括值、是否可以操作、是否顯示和標題。沒有列出的欄位和屬性維持不變。

```js
indium.fields({ finish: { shown: true, title: '停在這裡並存檔' } });
```

## `files()`

```ts
indium.files(files: FileReport[]): void
```

{{call report.files}}

回報任務包含哪些檔案。每次呼叫都要提供完整的清單。

| 屬性 | 型別 | 說明 |
|---|---|---|
| `path` | `string` | 檔案在任務資料夾裡的位置，必須和磁碟上的名稱一致 |
| `size` | `number` | 檔案的大小，確定時才提供 |
| `received` | `number` | 已經收到的位元組數 |
| `ready` | `number \| [number, number][]` | 已經可以讀取的部分，可以是從開頭算起的長度，也可以是多段的 `[開始, 結束]`。提供之後，使用者可以邊下載邊播放 |
| `film` | [`Film`](#film) | 以時間播放的影片的資訊 |
| `origin` | `string \| `[`RequestSpec`](types.md#requestspec) | 尚未下載的部分可以從哪裡讀取。提供之後，使用者可以邊下載邊播放 |

任務完成時保留哪些檔案，由 [`start.kind`](engine.md#engineonstart) 決定：

| `kind` | 保留的內容 |
|---|---|
| `file` | 回報過的一個檔案 |
| `folder` | 整個資料夾 |
| `unknown` | 只回報一個檔案時，結果是一個檔案；回報多個時，結果是資料夾。沒有回報的檔案會刪除 |

```js
indium.files([{ path: 'a.mp4', size: 9000000, received: 3000000, ready: [[0, 2000000], [8000000, 9000000]] }]);
```

## `state()`

```ts
indium.state(state: State): void
```

{{call report.state}}

更改任務的狀態。

| 值 | 說明 |
|---|---|
| `'running'` | 正在執行 |
| `'elsewhere'` | 正在執行，而且 App 不在前景時，工作仍會在其他地方繼續，例如伺服器上 |
| `'completed'` | 已經完成。回報之前必須先回報 `files` |
| `'seeding'` | 下載已經完成，仍在上傳。App 重新啟動或回到前景後，會再次呼叫 [`onStart`](engine.md#engineonstart)，狀態維持不變。使用者停止上傳時，程式收到 [`onStop`](engine.md#engineonstop) 的 `pause`，任務變成完成 |
| `{ failed: string }` | 失敗，值是原因 |
| `{ needsUser: string }` | 等待使用者按下繼續，值是說明文字。需要詢問使用者時，改用 [`indium.prompt`](prompt.md) |
| `{ needsLogin: string \| true, message?: string }` | 登入已經過期。使用者重新登入後，任務會自動繼續。值是[帳號](settings.md#accounts)的 id，`true` 代表第一個帳號 |

回報 `completed`、`failed` 或 `needsLogin` 之後，程式會結束。

## `save()`

```ts
indium.save(value: any): void
```

{{call report.save}}

保存繼續下載所需的內容。下次啟動時可以從 `start.saved` 取得。內容必須能轉換成 JSON。

## `setFileName()`

```ts
indium.setFileName(name: string): void
```

{{call report.setFileName}}

設定任務的名稱。使用者已經取過名稱時（`start.name` 不是 `null`），呼叫沒有作用。任務完成之前都可以呼叫，但資料夾只能設定一次。

## `Film`

以時間播放的影片的資訊，用在長度持續增加或不依照順序下載的影片。時間的單位是秒。檔案必須是分段的 MP4（fMP4），而且不能提供 `size`。

| 屬性 | 型別 | 說明 |
|---|---|---|
| `from`、`to` | `number` | 可以取得的時間範圍 |
| `live` | `boolean` | 是否是直播 |
| `lost` | `[number, number][]` | 無法取得的部分。播放器不會等待這些部分，但會等待其他尚未下載的部分 |

```js
indium.files([{ path: 'a.mp4', ready: 52000000, film: { from: 0, to: 6000, live: false, lost: [[750, 756]] } }]);
```
