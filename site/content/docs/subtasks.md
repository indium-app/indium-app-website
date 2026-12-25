---
title: 子任務
nav: 子任務
description: 請 App 內建的引擎把檔案抓進任務資料夾。不問使用者，也不出現在下載列表。
---
# 子任務

| | |
|---|---|
| 可用 | Task。守護進程用 [`indium.task(id)`](daemon.md#task) |
| 權限 | [`network`](permissions.md) |

大檔案用這個抓，不要用 `fetch`：能續傳，App 在背景時也會繼續。

{{summary}}

## `create()`

```ts
indium.create(options: SubtaskOptions): Promise<Subtask>
```

{{call subtasks.create}}

建立子任務。消息送到 [`onChild`](engine.md#engineonchild)。

**參數** `SubtaskOptions`

| 屬性 | 型別 | 預設 | |
|---|---|---|---|
| `files` | [`FileSpec[]`](types.md#filespec) | | 沒有 `name` 就用伺服器給的。網址要完整 |
| `engine` | `string` | `builtin/http`；有 `proxy`、`fingerprint`、`skipVerify` 時是 `builtin/libcurl` | `builtin/*`，或 `auto` 由 App 選 |
| `options` | `object` | | [給引擎的選項](types.md#內建引擎的選項) |
| `firewall` | [`FirewallRules`](permissions.md#防火牆) | | 比插件的規則再收緊 |

**錯誤** `TypeError`：不是內建的引擎；沒有檔案；代號用過了；網頁做的檔案和別的檔案放在一起；子任務裡再建立子任務。

**備註**

- 任務暫停、刪除時跟著暫停、刪除。
- 下載完才會出現在資料夾裡，同名的會被換掉。
- 一個任務同時下載的檔案有上限，使用者在設定裡改（預設 16）。超過的排隊，`state` 是 `queued`；使用者正在播的優先。

```js
await indium.create({
  files: [{ name: 'video.mp4', request: { url: descriptor.requests[0].url } }],
  engine: 'builtin/hls',
});
```

## 登入過期

請求有 `cookies: 'jar'` 的子任務收到 401、403 時不算失敗：

1. 子任務的 `needsLogin` 是 `true`，正在下載的繼續，還沒開始的先等。
2. 任務顯示「需要登入」。
3. 使用者登入後，卡住的子任務用新的登入重抓。登入後又是 401、403 才是 `failed`。

程式不用做事。其他的子任務收到 401、403 是 `failed`。

## `Subtask`

{{call subtask.pause subtask.resume subtask.remove}}

子任務。屬性是拿到它時的狀態。

| 屬性 | 型別 | |
|---|---|---|
| `kind`、`id`、`engine` | `string` | `kind` 是 `subtask`，見 [handle](types.md#handle) |
| `state` | [`TaskState`](tasks.md#taskstate) | |
| `received` | `number` | |
| `expected` | `number` | 知道才有 |
| `files` | `{ path, size, received }[]` | 在任務資料夾裡的位置 |
| `error` | `string` | 失敗才有 |
| `needsLogin` | `boolean` | [等使用者登入](#登入過期)時是 `true` |
| `pause()`、`resume()`、`remove()` | `() => Promise<void>` | |

`create()` 回傳的只有 `kind`、`id`、`engine` 和函式，其他的在 [`onChild`](engine.md#engineonchild) 和 [`start.children`](engine.md#engineonstart) 裡。
