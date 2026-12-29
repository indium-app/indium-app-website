---
title: Task
nav: Task
description: 解析連結、下載。每個任務一份。
---
# Task

| 你拿到 | 你給 |
|---|---|
| 網址或檔案、選項 | 裡面有哪些檔案 |
| 開始、改了選項、要停了 | 進度、檔案、結果 |
| 子任務、網頁、播放位置的消息 | |

| | |
|---|---|
| 宣告 | [`engine`](manifest.md#engine) |
| runtime | [`js`](js.md)、[`wasm`](wasm.md) |
| 可以用 | [回報](report.md)、[子任務](subtasks.md)、[提問](prompt.md)、[背景網頁](web.md)、[資料](storage.md)、[網路](network.md)、[檔案](files.md)、[加速](media.md) |

App 呼叫這些函式，你用 `indium.engine` 註冊。需要的才寫。[守護進程](daemon.md)也用這一組，每個事件多一個 `task`，是任務的 id。

{{summary}}

處理函式的規則：

- 丟出錯誤，任務就失敗。[`MessageError`](js.md#messageerror) 照原文顯示。`onPage`、`onStop` 的錯誤只寫進紀錄。
- 前一個結束才呼叫下一個，`onPage` 除外。不要在 `onStart` 裡等子任務完成。
- 一個最久 60 秒，等使用者和 FFmpeg 的時間不算。`onAdd` 沒有限制。

## 生命週期

`onAdd` 在任務建立之前，用另一個執行環境，回答完就結束。

每個任務一個執行環境：

1. 啟動，執行 `entry`，呼叫 `onStart`。
2. 有消息時呼叫其他的函式。
3. 回報 `completed`、`failed` 或 `needsLogin`，或使用者暫停、刪除時結束。

**中間隨時可能被結束，之後再從第 1 步開始**，例如 App 進背景。所以：

- 用 [`indium.save()`](report.md#save) 隨時留下進度，下次在 `start.saved`。
- 大檔案用[子任務](subtasks.md)抓。App 在背景時子任務會繼續。
- 啟動時已經完成的子任務只出現在 `start.children`，不會再送 `onChild`。

## `engine.onAdd()`

```ts
indium.engine.onAdd(fn: (request: AddRequest, options: object) => Answer): void
```

{{called engine.add}}

回答要不要收一個網址或檔案，裡面有哪些檔案。使用者貼上[認得](manifest.md#accepts)的連結、選了[認得](manifest.md#parameters)的檔案，或在新增下載視窗選了這個插件時呼叫，一次一行。

**參數**

| 名稱 | 型別 | |
|---|---|---|
| `request` | [`AddRequest`](#addrequest) | 網址或檔案 |
| `options` | `object` | [`newTask`](settings.md#位置) 欄位的值 |

**回傳** `Answer`

| 值 | 結果 |
|---|---|
| `null` | 不收，問下一個認得的插件 |
| `true` | 照原樣收，下載的就是 `request`。沒有註冊 `onAdd` 也一樣 |
| `{ name?, files }` | `files` 是[檔案](types.md#filespec)的清單，使用者可以勾選。只有一個檔案，又沒有 `name` 和 `path` 時，就是那個檔案；其他的做成叫 `name` 的資料夾 |
| [`indium.needsLogin()`](storage.md#needslogin) | 打開登入視窗，登入後再問一次 |
| [`indium.needsSettings()`](storage.md#needssettings) | 打開插件的設定頁 |

**錯誤**

| 丟出 | 結果 |
|---|---|
| [`MessageError`](js.md#messageerror) | 照原文顯示，不問別的插件 |
| 其他 | 問下一個一樣精確的插件，都失敗時顯示第一個錯誤 |

**備註**

- 可以連線、[開網頁](web.md)、[問使用者](prompt.md)。任務還不存在，不能用 [`indium.fs`](files.md)、[回報](report.md)、[`indium.create`](subtasks.md)。
- 使用者關掉視窗時，程式就結束。
- 檔案沒寫 `request` 時，就是傳進來的那個。
- `onStart` 要用的資料寫在檔案的 `request` 和 `labels`，在 [`descriptor.requests`](types.md#taskdescriptor) 原樣拿到。
- 使用者填的代理、指紋、不檢查憑證，自動用在 `fetch` 和回傳的檔案。

**範例**

```js
indium.engine.onAdd(async (request, options) => {
  const album = await (await fetch(request.url + '.json')).json();
  return {
    name: album.title,
    files: album.photos.map((photo) => ({ name: photo.name, request: { url: photo[options.size ?? 'large'], headers: { Referer: request.url } } })),
  };
});
```

## `engine.onStart()`

```ts
indium.engine.onStart(fn: (start: StartEvent) => void): void
```

{{called engine.start}}

任務開始、繼續，或程式重新啟動。沒有註冊時，App 把使用者選的檔案各開一個[子任務](subtasks.md)，加總進度和結果。

**參數** `StartEvent`

| 屬性 | 型別 | |
|---|---|---|
| `task` | `string` | 任務的 id |
| `descriptor` | [`TaskDescriptor`](types.md#taskdescriptor) | 要下載什麼 |
| `files` | `{ name, path, size }[]` | 每個檔案的位置。使用者可能改過檔名，以這裡為準 |
| `kind` | `'file' \| 'folder' \| 'unknown'` | [結果的樣子](report.md#files) |
| `name` | `string \| null` | 使用者取的名字 |
| `saved` | `any` | 上次 `indium.save()` 存的，沒有是 `null` |
| `children` | [`Subtask[]`](subtasks.md#subtask) | 已經有的子任務 |
| `pages` | [`Page[]`](web.md#page) | 已經有的網頁。交來的分頁恢復不了時也在，[`gone`](types.md#handle) 是原因 |
| `priority` | [`WantedFile[]`](#wantedfile) | 已經在播的檔案 |
| `file` | [`PickedFile`](files.md#pickedfile)` \| null` | 使用者選的檔案 |
| `again` | `string[]` | 使用者要重新下載的檔案，不管 `saved` 怎麼說 |
| `idle` | `boolean` | 任務沒在跑，啟動程式只為了接下來的 [`onUpdate`](#engineonupdate)。回報別的狀態才會變成執行中 |
| `choose` | `boolean` | 使用者沒等到清單就建立了任務，要自己選。拿到清單後呼叫 [`indium.prompt.files()`](prompt.md#promptfiles) |

**範例**

```js
indium.engine.onStart(async ({ descriptor, files, children }) => {
  const [child] = children;
  if (!child) await indium.create({ files: [{ name: files[0].name, request: descriptor.requests[0] }] });
  if (child?.state === 'completed') await finish(child);
  if (child?.state === 'failed') indium.state({ failed: child.error });
});
```

## `engine.onUpdate()`

```ts
indium.engine.onUpdate(fn: (update: Update) => void): void
```

{{called engine.update}}

使用者對任務做了什麼。`Update` 一次是一種：

| | |
|---|---|
| `{ options }` | 改了 [`taskOptions`](settings.md#位置) 的值 |
| `{ action }` | 按了 `action` 型的欄位，值是它的 `name` |
| `{ descriptor }` | 任務的內容換了 |
| `{ leftOut: string[] }` | 不要這些檔案 |
| `{ renamed: { from, to } }` | 檔案改名 |
| `{ again: string[] }` | 重新下載這些檔案。原本的已經刪掉 |

- 檔案是任務資料夾裡的位置。最後三種要宣告 [`handles`](manifest.md#handles)。
- 沒在跑的任務，改的值下次在 `start.descriptor`，要重新下載的在 `start.again`。
- 有 [`always`](settings.md#field) 的欄位，任務沒在跑時也會啟動程式：先呼叫 `onStart`（`idle` 是 `true`），再呼叫這個。只有一個檔案的任務，這時任務資料夾是空的。

## `engine.onChild()`

```ts
indium.engine.onChild(fn: (event: { type: string; child: Subtask }) => void): void
```

{{called engine.child}}

[子任務](subtasks.md)有消息。

| `type` | |
|---|---|
| `progress` | 進度 |
| `finished` | 完成，檔案已經在任務資料夾 |
| `failed` | 失敗，原因在 `child.error` |
| `state` | 其他的狀態改變，例如[要登入](subtasks.md#登入過期) |

## `engine.onPage()`

```ts
indium.engine.onPage(fn: (event: PageEvent) => void): void
```

{{called engine.page}}

任務的[背景網頁](web.md)有消息，見 [`PageEvent`](web.md#pageevent)。

## `engine.onPriority()`

```ts
indium.engine.onPriority(fn: (event: { files: WantedFile[] }) => void): void
```

{{called engine.priority}}

有人在播任務裡的檔案，或要先下載其中幾個，說明先後順序。

- 只影響先後，不影響結果。先抓這裡列的，再回來補其他的；還有缺就不能說完成。
- 每次都是全部。這次沒列的就不急了，空的表示沒有人在播。
- 沒有註冊時，檔案照原本的順序下載。
- 子任務抓的檔案，位置和檔名跟任務的一樣時，由 App 處理。

## `engine.onStop()`

```ts
indium.engine.onStop(fn: (stop: StopEvent) => void): void
```

{{called engine.stop}}

要停了。有 5 秒收尾，進背景時 2 秒。

| 屬性 | 型別 | |
|---|---|---|
| `reason` | `'pause' \| 'background' \| 'cancel'` | `cancel` 是任務被刪除 |
| `deleteFiles` | `boolean` | `cancel` 才有。使用者要連檔案一起刪 |
| `descriptor`、`saved` | | `cancel` 才有。和 [`onStart`](#engineonstart) 的一樣 |

- 這時回報已經沒有作用，包括 `indium.save()`。
- 進背景時子任務還在抓的，不會收到。
- 宣告 [`handles: ["remove"]`](manifest.md#handles) 時，沒在跑的任務被刪除也會收到，有 30 秒。用來刪掉留在別處的東西。

## `AddRequest`

網址或檔案，一次一種。

| 屬性 | 型別 | |
|---|---|---|
| `url` | `string` | |
| `method`、`headers`、`body`、`proxy`、`fingerprint`、`skipVerify` | | 和 [`RequestSpec`](types.md#requestspec) 一樣。只有 [`parameters`](manifest.md#parameters) 列的 |
| `file` | [`PickedFile`](files.md#pickedfile) | 使用者選的檔案，代替 `url` 和其他的 |
| `name` | `string?` | 網頁或插件給的檔名；檔案的名稱 |
| `size` | `number?` | 位元組 |

## `WantedFile`

| 屬性 | 型別 | |
|---|---|---|
| `path` | `string` | |
| `rank` | `number` | `1` 正在播，`2` 接著要播，`3` 使用者要先下載 |
| `ranges` | `[number, number][]` | 接下來要用的位元組，不含結束，急的在前。可能包括已經有的，也可能超過結尾 |
| `times` | `[number, number][]` | 同一件事，單位是秒，照影片自己的時間。不知道多大的檔案看這個 |

```js
[{ path: 'a.mp4', rank: 1, ranges: [[3000000, 7194304]], times: [] },
 { path: 'b.mp4', rank: 2, ranges: [[0, 4194304]], times: [] }]
```

## 範例

下載被切成好幾段的檔案，再接起來。

{{file examples/parts/plugin.json}}

{{file examples/parts/engine.js}}
