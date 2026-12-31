---
title: 建立任務
nav: 建立任務
description: 請使用者新增下載，以及查詢和管理插件自己的任務。
---
# 建立任務

插件的 UI 或守護進程可以用 `indium.tasks` 建立下載任務。建立任務一定要經過使用者確認：App 會打開內容已經填好的新增下載視窗，使用者可以修改、確認或取消。

| 項目 | 內容 |
|---|---|
| 可用的程式 | UI、守護進程 |
| 權限 | [`tasks`](permissions.md) |

{{summary}}

## `tasks.create()`

```ts
indium.tasks.create(options: CreateOptions): Promise<TaskHandle | null>
```

{{call tasks.create}}

打開內容已經填好的新增下載視窗，並在使用者確認後建立一個任務。

**參數** `CreateOptions`

| 屬性 | 型別 | 預設 | 說明 |
|---|---|---|---|
| `files` | [`FileSpec[]`](types.md#filespec) | | 要下載的檔案 |
| `name` | `string` | | 資料夾的名稱。任務只有一個檔案時，是任務的標題，檔名則寫在檔案的 `name` |
| `folder` | `boolean` | 檔案超過一個時是 `true` | 是否建立成資料夾 |
| `engine` | `string` | 由 App 選擇 | 整個任務使用的[引擎](types.md#引擎)。有多個檔案時，引擎必須支援 [`url[]`](manifest.md#parameters) |
| `options` | `object` | | 給引擎的選項。插件的選項是它的 [`newTask`](settings.md#位置) 欄位，內建引擎的選項見[這份清單](types.md#內建引擎的選項) |
| `origin` | `string` | | 來源網頁的網址，用來解析相對的網址 |
| `request` | `string` | | 這次詢問的名稱，會由 [`onAnswer`](#tasksonanswer) 交回 |

**回傳** 建立的任務，型別是 [`TaskHandle`](#taskhandle)。使用者取消時是 `null`。

**錯誤**

| 丟出的錯誤 | 原因 |
|---|---|
| `TypeError` | 沒有檔案；`folder` 是 `false` 但有多個檔案；`engine` 是 `'self'` 但插件沒有引擎；同一個檔案同時有 `ref` 和 `request`；網頁產生的檔案和其他檔案放在同一個任務 |
| `MessageError` | App 在背景；代號已經使用過或失效；引擎的一個任務只接受一個網址，但有多個檔案 |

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

取得這個插件的所有任務。

## `tasks.handle()`

```ts
indium.tasks.handle(id: string): Promise<TaskHandle | null>
```

{{call tasks.handle}}

重新取得由守護進程管理的任務，通常用在程式重新啟動之後。使用者已經刪除任務或收回管理權時，回傳 `null`。

## `tasks.onAnswer()`

```ts
indium.tasks.onAnswer(fn: (request: string | null, task: TaskHandle | null) => void): void
```

{{called daemon.answer}}

註冊接收回答的函式。程式在使用者回答之前結束時，`tasks.create` 無法回傳結果，App 會在下次啟動程式後從這裡交回答案。`request` 是呼叫 `create` 時提供的名稱。

## `TaskHandle`

{{call task.add task.info task.pause task.resume}}

用 `create` 建立的任務。

| 屬性 | 型別 | 說明 |
|---|---|---|
| `kind`、`id` | `string` | 種類和任務的 id。`kind` 是 `task`，見 [handle](types.md#handle) |
| `managed` | `boolean` | 任務是否由這個插件管理。只有守護進程建立的任務會是 `true`，也只有這時才能使用以下的函式 |
| `add(files)` | `(FileSpec[]) => Promise<string[]>` | 在任務裡加入檔案，不需要再詢問使用者，並回傳檔案的 id。只適用於資料夾任務，而且只能使用網址，不能使用代號 |
| `info()` | `() => Promise<TaskInfo>` | 取得任務的詳細資訊 |
| `pause()` | `() => Promise<true>` | 暫停任務 |
| `resume()` | `() => Promise<true>` | 繼續任務。App 必須在前景 |

使用者收回管理權、刪除任務或停用插件之後，這些函式會丟出 `InvalidStateError`。

```js
const folder = await indium.tasks.create({ name: 'Inbox', folder: true, engine: 'self', files });
await folder.add([{ name: '3.mp3', request: 'https://inbox.example/3.mp3' }]);
```

## `TaskSummary`

任務的摘要。

| 屬性 | 型別 | 說明 |
|---|---|---|
| `id`、`title` | `string` | 任務的 id 和標題 |
| `state` | [`TaskState`](#taskstate) | 任務的狀態 |
| `received` | `number` | 已經下載的位元組數 |
| `expected` | `number \| null` | 全部的位元組數，未知時是 `null` |
| `engine` | `string` | 任務使用的引擎 |

## `TaskInfo`

任務的詳細資訊，包含每個檔案的狀態。

| 屬性 | 型別 | 說明 |
|---|---|---|
| `id`、`title`、`state`、`received`、`expected` | | 和 [`TaskSummary`](#tasksummary) 相同 |
| `files` | `object[]` | 每個檔案的 `id`、`name`、`path`、`state`、`received` 和 `expected` |

## `TaskState`

任務或子任務的狀態。

| 值 | 說明 |
|---|---|
| `queued` | 正在排隊 |
| `downloading` | 正在下載 |
| `paused` | 已經暫停 |
| `needsForeground` | 等待 App 回到前景 |
| `needsUser` | 等待使用者處理 |
| `seeding` | 下載已經完成，仍在上傳 |
| `completed` | 已經完成 |
| `failed` | 失敗 |
| `removed` | 已經刪除。只會出現在 [`task`](ui.md#task) 事件 |
