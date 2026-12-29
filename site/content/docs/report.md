---
title: 回報
nav: 回報
description: 告訴 App 進度、有哪些檔案、結束了沒，和留下進度。
---
# 回報

| | |
|---|---|
| 可用 | Task。守護進程用 [`indium.task(id)`](daemon.md#task) |

都是同步的，沒有回傳值。

{{summary}}

## `stages()`

```ts
indium.stages(stages: { id: string; title: string; weight?: number }[]): void
```

{{call report.stages}}

任務分成幾段。App 顯示現在這段的名稱和進度；即時動態這類只有一條進度的地方，用 `weight` 算整體。

- 不呼叫就是只有一段。
- 隨時可以再呼叫，換成新的。
- `weight` 是和其他段比的份量，不寫是 `1`。

```js
indium.stages([{ id: 'download', title: '下載中', weight: 80 }, { id: 'convert', title: '轉檔中', weight: 20 }]);
indium.progress({ stage: 'convert', fraction: 0.3 });  // 這段 30%，整體 86%
```

## `progress()`

```ts
indium.progress(progress: Progress): void
```

{{call report.progress}}

回報進度。有 `stages` 時，是那一段的進度。

| 屬性 | 型別 | |
|---|---|---|
| `stage` | `string` | 哪一段的 `id`。不寫是現在這段 |
| `received` | `number` | 收到的位元組 |
| `expected` | `number` | 全部的位元組 |
| `fraction` | `number` | 0 到 1，不是用位元組算的時候用 |
| `rate`、`uploadRate` | `number` | 每秒的位元組 |
| `phase` | `string` | 正在做什麼 |
| `info` | `object` | [`taskInfo`](settings.md#位置) 欄位的值，每次都是全部 |

```js
indium.progress({ received: 1200, expected: 5000, phase: '第 3 段', info: { peers: 3 } });
```

## `fields()`

```ts
indium.fields(fields: { [name: string]: { value?: any; enabled?: boolean; shown?: boolean; title?: string } }): void
```

{{call report.fields}}

改變任務詳細頁上 [`taskOptions`](settings.md#位置) 欄位現在的樣子。沒寫的維持原樣。

```js
indium.fields({ finish: { shown: true, title: '停在這裡並存檔' } });
```

## `files()`

```ts
indium.files(files: FileReport[]): void
```

{{call report.files}}

回報任務有哪些檔案。每次都是全部。

| 屬性 | 型別 | |
|---|---|---|
| `path` | `string` | 任務資料夾裡的位置，照磁碟上的名稱寫 |
| `size` | `number` | 確定才寫 |
| `received` | `number` | |
| `ready` | `number \| [number, number][]` | 已經能讀的部分：從頭算起的長度，或好幾段 `[開始, 結束]`。寫了就能邊下邊播 |
| `film` | [`Film`](#film) | 用時間播的影片 |
| `origin` | `string \| `[`RequestSpec`](types.md#requestspec) | 還沒拿到的部分可以從哪裡讀。寫了就能邊下邊播 |

完成時留下哪些檔案，看 [`start.kind`](engine.md#engineonstart)：

| `kind` | |
|---|---|
| `file` | 留下回報過的一個檔案 |
| `folder` | 整個資料夾都留下 |
| `unknown` | 回報了一個就是檔案，好幾個就是資料夾。沒回報的刪掉 |

```js
indium.files([{ path: 'a.mp4', size: 9000000, received: 3000000, ready: [[0, 2000000], [8000000, 9000000]] }]);
```

## `state()`

```ts
indium.state(state: State): void
```

{{call report.state}}

改變任務的狀態。

| 值 | |
|---|---|
| `'running'` | 執行中 |
| `'elsewhere'` | 執行中，而且 App 不在前面時也在別的地方繼續，例如伺服器上 |
| `'completed'` | 完成。先回報 `files` |
| `'seeding'` | 下載完了，還在上傳。App 重開或回前景後會再執行 [`onStart`](engine.md#engineonstart)，狀態不變。使用者停止時收到 [`onStop`](engine.md#engineonstop) 的 `pause`，任務變成完成 |
| `{ failed: string }` | 失敗 |
| `{ needsUser: string }` | 等使用者按繼續。要問問題用 [`indium.prompt`](prompt.md) |
| `{ needsLogin: string \| true, message?: string }` | 登入過期。使用者登入後自動再開始。值是[帳號](settings.md#accounts)的 id，`true` 是第一個 |

`completed`、`failed`、`needsLogin` 之後程式就結束。

## `save()`

```ts
indium.save(value: any): void
```

{{call report.save}}

保存進度，下次在 `start.saved`。要能轉成 JSON。

## `setFileName()`

```ts
indium.setFileName(name: string): void
```

{{call report.setFileName}}

替任務取名字。使用者取過（`start.name` 不是 `null`）就不會改。完成之前都能用，資料夾只能取一次。

## `Film`

一直變長或跳著抓的影片，單位是秒。檔案要是分段的 MP4（fMP4），不寫 `size`。

| 屬性 | 型別 | |
|---|---|---|
| `from`、`to` | `number` | 拿得到的範圍 |
| `live` | `boolean` | 直播 |
| `lost` | `[number, number][]` | 不會有了的部分。其他的缺口播放器會等 |

```js
indium.files([{ path: 'a.mp4', ready: 52000000, film: { from: 0, to: 6000, live: false, lost: [[750, 756]] } }]);
```
