---
title: 子任務
nav: 子任務
description: 由 App 內建的引擎把檔案下載到任務資料夾。不需要詢問使用者，也不會出現在下載清單上。
---
# 子任務

子任務是插件的任務交給 App 內建引擎的下載工作。檔案會下載到任務的資料夾，過程中不需要詢問使用者，也不會在下載清單上顯示為另一個任務。

下載大檔案時應該使用子任務，而不是 `fetch`。子任務可以續傳，而且 App 在背景時仍會繼續下載。

| 項目 | 內容 |
|---|---|
| 可用的程式 | Task。守護進程使用 [`indium.task(id)`](daemon.md#task) 的 `create` |
| 權限 | [`network`](permissions.md) |

{{summary}}

## `create()`

```ts
indium.create(options: SubtaskOptions): Promise<Subtask>
```

{{call subtasks.create}}

建立一個子任務。後續的消息會送到 [`onChild`](engine.md#engineonchild)。

**參數** `SubtaskOptions`

| 屬性 | 型別 | 預設 | 說明 |
|---|---|---|---|
| `files` | [`FileSpec[]`](types.md#filespec) | | 要下載的檔案。沒有 `name` 時，使用伺服器提供的檔名。網址必須完整 |
| `engine` | `string` | `builtin/http`；使用 `proxy`、`fingerprint` 或 `skipVerify` 時是 `builtin/libcurl` | 使用的引擎，可以是 `builtin/*`，或由 App 選擇的 `auto` |
| `options` | `object` | | [給引擎的選項](types.md#內建引擎的選項) |
| `firewall` | [`FirewallRules`](permissions.md#防火牆) | | 額外的防火牆規則，只能比插件的規則更嚴格 |

**錯誤** 以下的情況會丟出 `TypeError`：引擎不是內建的引擎；沒有檔案；代號已經使用過；網頁產生的檔案和其他檔案放在同一個子任務；在子任務裡再建立子任務。

**備註**

- 任務暫停或刪除時，子任務會一併暫停或刪除。
- 檔案在下載完成之後才會出現在任務資料夾裡。資料夾裡有同名的檔案時，會被取代。
- 一個任務同時下載的檔案數量有上限，使用者可以在設定裡更改，預設是 16。超過上限的檔案會排隊，`state` 是 `queued`。使用者正在播放的檔案優先下載。

```js
await indium.create({
  files: [{ name: 'video.mp4', request: { url: descriptor.requests[0].url } }],
  engine: 'builtin/hls',
});
```

## 登入過期

請求使用 `cookies: 'jar'` 的子任務收到狀態 401 或 403 時，App 會視為登入過期，而不是下載失敗，並依照以下的順序處理：

1. 子任務的 `needsLogin` 變成 `true`。正在下載的子任務繼續執行，尚未開始的子任務先等待。
2. 任務顯示「需要登入」。
3. 使用者登入之後，停住的子任務以新的登入重新下載。登入之後仍然收到 401 或 403 時，子任務才會變成 `failed`。

這個過程由 App 處理，程式不需要做任何事。沒有使用 `cookies: 'jar'` 的子任務收到 401 或 403 時，會直接變成 `failed`。

## `Subtask`

{{call subtask.pause subtask.resume subtask.remove}}

一個子任務。物件的屬性是取得當時的狀態。

| 屬性 | 型別 | 說明 |
|---|---|---|
| `kind`、`id`、`engine` | `string` | 種類、識別名稱和使用的引擎。`kind` 是 `subtask`，見 [handle](types.md#handle) |
| `state` | [`TaskState`](tasks.md#taskstate) | 子任務的狀態 |
| `received` | `number` | 已經下載的位元組數 |
| `expected` | `number` | 全部的位元組數，已知時才有 |
| `files` | `{ path, size, received }[]` | 檔案在任務資料夾裡的位置、大小和進度 |
| `error` | `string` | 失敗的原因，失敗時才有 |
| `needsLogin` | `boolean` | 是否正在[等待使用者登入](#登入過期) |
| `pause()`、`resume()`、`remove()` | `() => Promise<void>` | 暫停、繼續或刪除子任務 |

`create()` 回傳的物件只有 `kind`、`id`、`engine` 和函式。其他屬性會出現在 [`onChild`](engine.md#engineonchild) 和 [`start.children`](engine.md#engineonstart) 提供的物件裡。
