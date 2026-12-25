---
title: 建立任務
nav: 建立任務
description: indium.tasks：請使用者新增任務，和管理自己的任務。
---
# 建立任務

| | |
|---|---|
| 可用 | UI、守護進程 |
| 權限 | [`tasks`](permissions.md) |

{{summary}}

## `tasks.create()`

```ts
indium.tasks.create(options: CreateOptions): Promise<TaskHandle | null>
```

{{call tasks.create}}

打開填好的新增下載視窗，確認後建立一個任務。使用者可以改、可以取消。

**參數** `CreateOptions`

| 屬性 | 型別 | 預設 | |
|---|---|---|---|
| `files` | [`FileSpec[]`](types.md#filespec) | | 要下載的檔案 |
| `name` | `string` | | 資料夾的名稱。只有一個檔案時是任務的標題，檔名寫在檔案的 `name` |
| `folder` | `boolean` | 檔案超過一個 | 做成資料夾 |
| `engine` | `string` | 由 App 選 | 整個任務的[引擎](types.md#引擎)。好幾個檔案時要能收 [`url[]`](manifest.md#parameters) |
| `options` | `object` | | 給引擎的選項：插件的是它的 [`newTask`](settings.md#位置)，[內建的](types.md#內建引擎的選項) |
| `origin` | `string` | | 來源網頁，相對的網址接在它後面 |
| `request` | `string` | | 這次詢問的名稱，[`onAnswer`](#tasksonanswer) 會交回來 |

**回傳** [`TaskHandle`](#taskhandle)。使用者取消是 `null`。

**錯誤**

| 丟出 | |
|---|---|
| `TypeError` | 沒有檔案；`folder: false` 卻有好幾個檔案；`engine: 'self'` 但插件沒有引擎；一個檔案同時有 `ref` 和 `request`；網頁做的檔案和別的檔案放在一起 |
| `MessageError` | App 在背景；代號用過了，或已經失效；引擎一個任務只收一個網址，卻有好幾個檔案 |

**範例**

```js
const task = await indium.tasks.create({
  name: '相簿',
  files: ['https://photos.example/1.jpg', { name: '2.jpg', request: { url: 'https://photos.example/2' } }],
});
```

## `tasks.mine()`

```ts
indium.tasks.mine(): Promise<TaskSummary[]>
```

{{call tasks.mine}}

這個插件的任務。

## `tasks.handle()`

```ts
indium.tasks.handle(id: string): Promise<TaskHandle | null>
```

{{call tasks.handle}}

拿回守護進程管理的任務。使用者刪了任務或收回管理權時是 `null`。

## `tasks.onAnswer()`

```ts
indium.tasks.onAnswer(fn: (request: string | null, task: TaskHandle | null) => void): void
```

{{called daemon.answer}}

程式在使用者回答之前結束時，下次啟動後從這裡收到答案。`request` 是 `create` 時給的。

## `TaskHandle`

{{call task.add task.info task.pause task.resume}}

`create` 建立的任務。

| 屬性 | 型別 | |
|---|---|---|
| `kind`、`id` | `string` | `kind` 是 `task`，見 [handle](types.md#handle) |
| `managed` | `boolean` | 由這個插件管理。只有守護進程是 `true`，以下的函式也只有這時才有 |
| `add(files)` | `(FileSpec[]) => Promise<string[]>` | 加檔案，不再問使用者。只限資料夾任務，只能用網址，不能用代號。回傳檔案的 id |
| `info()` | `() => Promise<TaskInfo>` | |
| `pause()` | `() => Promise<true>` | |
| `resume()` | `() => Promise<true>` | App 要在前景 |

使用者收回管理權、刪了任務、停用插件後，丟出 `InvalidStateError`。

```js
const folder = await indium.tasks.create({ name: 'Inbox', folder: true, engine: 'self', files });
await folder.add([{ name: '3.mp3', request: 'https://inbox.example/3.mp3' }]);
```

## `TaskSummary`

| 屬性 | 型別 | |
|---|---|---|
| `id`、`title` | `string` | |
| `state` | [`TaskState`](#taskstate) | |
| `received` | `number` | 位元組 |
| `expected` | `number \| null` | |
| `engine` | `string` | |

## `TaskInfo`

| 屬性 | 型別 | |
|---|---|---|
| `id`、`title`、`state`、`received`、`expected` | | 和 [`TaskSummary`](#tasksummary) 一樣 |
| `files` | `object[]` | `id`、`name`、`path`、`state`、`received`、`expected` |

## `TaskState`

| 值 | |
|---|---|
| `queued` | 排隊 |
| `downloading` | 下載中 |
| `paused` | 暫停 |
| `needsForeground` | 等 App 回到前景 |
| `needsUser` | 等使用者處理 |
| `seeding` | 下載完了，還在上傳 |
| `completed` | 完成 |
| `failed` | 失敗 |
| `removed` | 刪掉了。只出現在 [`task`](ui.md#task) 事件 |
