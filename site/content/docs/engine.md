---
title: Task
nav: Task
description: 解析連結和執行下載的程式。每個任務各自執行一份。
---
# Task

Task 是插件裡負責下載的程式。它有兩項工作：任務建立之前，解析使用者提供的連結或檔案，回傳其中有哪些檔案；任務建立之後，執行下載，並回報進度和結果。

Task 由 App 主動呼叫。程式用 `indium.engine` 註冊處理函式，App 在使用者新增連結、開始任務、更改選項或停止任務時呼叫對應的函式。子任務、背景網頁和播放位置的消息也以相同的方式送達。只需要註冊用得到的函式。

| 項目 | 內容 |
|---|---|
| 宣告 | [`engine`](manifest.md#engine) |
| runtime | [`js`](js.md)、[`wasm`](wasm.md) |
| 可用的功能 | [回報](report.md)、[子任務](subtasks.md)、[提問](prompt.md)、[背景網頁](web.md)、[資料](storage.md)、[網路](network.md)、[檔案](files.md)、[加速](media.md) |

[守護進程](daemon.md)也使用這一組函式。差別是每個事件多一個 `task` 屬性，值是任務的 id。

{{summary}}

所有處理函式都適用以下的規則：

- 函式丟出錯誤時，任務失敗。使用 [`MessageError`](js.md#messageerror) 時，訊息會原樣顯示給使用者。`onPage` 和 `onStop` 是例外，它們的錯誤只會寫入紀錄。
- 前一個函式結束後，App 才會呼叫下一個，`onPage` 除外。因此不能在 `onStart` 裡等待子任務完成。
- 一個函式最長可以執行 60 秒，等待使用者和 FFmpeg 的時間不計算在內。`onAdd` 沒有時間限制。

## 生命週期

`onAdd` 在任務建立之前執行。它使用獨立的執行環境，回答之後就結束，所以變數不會保留到 `onStart`。

任務建立之後，每個任務有自己的執行環境：

1. App 啟動執行環境，執行 `entry`，並呼叫 `onStart`。
2. 有新的消息時，App 呼叫其他的處理函式。
3. 程式回報 `completed`、`failed` 或 `needsLogin`，或使用者暫停、刪除任務時，執行環境結束。

**執行環境隨時可能結束，之後再從第 1 步開始**，例如 App 進入背景時。因此撰寫程式時要注意以下幾點：

- 使用 [`indium.save()`](report.md#save) 隨時保存進度。下次啟動時可以從 `start.saved` 取得。
- 使用[子任務](subtasks.md)下載大檔案。App 在背景時，子任務仍會繼續。
- 啟動時已經完成的子任務只會出現在 `start.children`，不會再觸發 `onChild`。

## `engine.onAdd()`

```ts
indium.engine.onAdd(fn: (request: AddRequest, options: object) => Answer): void
```

{{called engine.add}}

註冊解析連結或檔案的函式，由它決定是否接受，並回傳其中有哪些檔案。App 在以下的情況呼叫它，每次處理一行：使用者貼上[符合宣告](manifest.md#accepts)的連結、選擇[符合宣告](manifest.md#parameters)的檔案，或在新增下載視窗指定這個插件。

**參數**

| 名稱 | 型別 | 說明 |
|---|---|---|
| `request` | [`AddRequest`](#addrequest) | 使用者提供的網址或檔案 |
| `options` | `object` | [`newTask`](settings.md#位置) 欄位的值 |

**回傳** `Answer`

| 值 | 結果 |
|---|---|
| `null` | 不接受，App 繼續詢問下一個符合的插件 |
| `true` | 接受，並直接下載 `request` 本身。沒有註冊 `onAdd` 時的結果相同 |
| `{ name?, files }` | `files` 是[檔案](types.md#filespec)的清單，使用者可以從中勾選。清單只有一個檔案，而且沒有 `name` 和 `path` 時，任務就是那個檔案。其他情況會建立名稱為 `name` 的資料夾 |
| [`indium.needsLogin()`](storage.md#needslogin) | 打開登入視窗，使用者登入後再呼叫一次 |
| [`indium.needsSettings()`](storage.md#needssettings) | 打開插件的設定頁 |

**錯誤**

| 丟出的錯誤 | 結果 |
|---|---|
| [`MessageError`](js.md#messageerror) | 訊息原樣顯示給使用者，不再詢問其他插件 |
| 其他錯誤 | App 詢問下一個符合程度相同的插件。全部失敗時，顯示第一個錯誤 |

**備註**

- 函式可以連線、[打開網頁](web.md)和[詢問使用者](prompt.md)。由於任務還不存在，不能使用 [`indium.fs`](files.md)、[回報](report.md)和 [`indium.create`](subtasks.md)。
- 使用者關閉新增下載視窗時，程式會結束。
- 回傳的檔案沒有 `request` 時，使用傳入的 `request`。
- `onStart` 需要的資料可以寫在檔案的 `request` 和 `labels` 裡，之後從 [`descriptor.requests`](types.md#taskdescriptor) 原樣取得。
- 使用者填寫的代理、指紋和略過憑證檢查，會自動套用到 `fetch` 和回傳的檔案。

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

註冊開始下載的函式。任務開始、繼續，或執行環境重新啟動時，App 會呼叫它。沒有註冊時，App 會替使用者選擇的每個檔案建立一個[子任務](subtasks.md)，並彙總進度和結果。

**參數** `StartEvent`

| 屬性 | 型別 | 說明 |
|---|---|---|
| `task` | `string` | 任務的 id |
| `descriptor` | [`TaskDescriptor`](types.md#taskdescriptor) | 要下載的內容 |
| `files` | `{ name, path, size }[]` | 每個檔案的位置。使用者可能更改過檔名，應以這裡的內容為準 |
| `kind` | `'file' \| 'folder' \| 'unknown'` | [下載結果的形式](report.md#files) |
| `name` | `string \| null` | 使用者替任務取的名稱 |
| `saved` | `any` | 上次用 `indium.save()` 保存的內容，沒有時是 `null` |
| `children` | [`Subtask[]`](subtasks.md#subtask) | 已經建立的子任務 |
| `pages` | [`Page[]`](web.md#page) | 已經打開的網頁。轉移來的分頁無法恢復時仍會列出，原因在 [`gone`](types.md#handle) |
| `priority` | [`WantedFile[]`](#wantedfile) | 目前正在播放或需要優先下載的檔案 |
| `file` | [`PickedFile`](files.md#pickedfile)` \| null` | 使用者選擇的檔案 |
| `again` | `string[]` | 使用者要求重新下載的檔案。即使 `saved` 記錄為已完成，也應該重新下載 |
| `idle` | `boolean` | 值是 `true` 時，任務並沒有執行，啟動程式只是為了接下來的 [`onUpdate`](#engineonupdate)。程式回報其他狀態後，任務才會變成執行中 |
| `choose` | `boolean` | 值是 `true` 時，使用者在檔案清單出現之前就建立了任務，並要求自行選擇檔案。程式取得清單後，應呼叫 [`indium.prompt.files()`](prompt.md#promptfiles) |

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

註冊處理使用者操作的函式。使用者更改任務的選項或檔案時，App 會呼叫它。`Update` 每次只包含以下其中一種：

| 值 | 說明 |
|---|---|
| `{ options }` | 使用者更改了 [`taskOptions`](settings.md#位置) 的值 |
| `{ action }` | 使用者按下 `action` 種類的欄位，值是欄位的 `name` |
| `{ descriptor }` | 任務的內容改變了 |
| `{ leftOut: string[] }` | 使用者取消下載這些檔案 |
| `{ renamed: { from, to } }` | 使用者更改了檔名 |
| `{ again: string[] }` | 使用者要求重新下載這些檔案，原本的檔案已經刪除 |

- 檔案以任務資料夾裡的位置表示。最後三種操作需要宣告 [`handles`](manifest.md#handles)。
- 任務沒有執行時，更改的值會在下次啟動時出現在 `start.descriptor`，要重新下載的檔案會出現在 `start.again`。
- 任務有宣告 [`always`](settings.md#field) 的欄位時，即使任務沒有執行，使用者的操作也會啟動程式。App 會先呼叫 `onStart`（`idle` 是 `true`），再呼叫這個函式。任務只有一個檔案時，任務資料夾在這種情況下是空的。

## `engine.onChild()`

```ts
indium.engine.onChild(fn: (event: { type: string; child: Subtask }) => void): void
```

{{called engine.child}}

註冊處理[子任務](subtasks.md)消息的函式。

| `type` | 說明 |
|---|---|
| `progress` | 進度更新 |
| `finished` | 下載完成，檔案已經在任務資料夾裡 |
| `failed` | 下載失敗，原因在 `child.error` |
| `state` | 其他的狀態改變，例如[需要登入](subtasks.md#登入過期) |

## `engine.onPage()`

```ts
indium.engine.onPage(fn: (event: PageEvent) => void): void
```

{{called engine.page}}

註冊處理任務的[背景網頁](web.md)消息的函式。事件的內容見 [`PageEvent`](web.md#pageevent)。

## `engine.onPriority()`

```ts
indium.engine.onPriority(fn: (event: { files: WantedFile[] }) => void): void
```

{{called engine.priority}}

註冊調整下載順序的函式。使用者播放任務裡的檔案，或要求先下載其中幾個檔案時，App 會用它說明優先的順序。

- 優先順序只影響下載的先後，不影響結果。程式應該先下載這裡列出的部分，再補齊其他部分。所有內容都下載完之前，不能回報完成。
- 每次呼叫都包含完整的清單。沒有列出的檔案不再需要優先，空的清單表示沒有人在播放。
- 沒有註冊這個函式時，檔案依照原本的順序下載。
- 由子任務下載的檔案，位置和檔名與任務的檔案相同時，由 App 處理優先順序。

## `engine.onStop()`

```ts
indium.engine.onStop(fn: (stop: StopEvent) => void): void
```

{{called engine.stop}}

註冊在程式停止之前執行的函式。函式有 5 秒的時間完成收尾工作，因為 App 進入背景而停止時是 2 秒。

| 屬性 | 型別 | 說明 |
|---|---|---|
| `reason` | `'pause' \| 'background' \| 'cancel'` | 停止的原因，`cancel` 表示任務被刪除 |
| `deleteFiles` | `boolean` | 使用者是否要求一併刪除檔案。只有 `cancel` 時才有 |
| `descriptor`、`saved` | | 內容和 [`onStart`](#engineonstart) 的相同。只有 `cancel` 時才有 |

- 在這個函式裡回報已經沒有作用，包括 `indium.save()`。
- App 進入背景時，如果子任務仍在下載，不會呼叫這個函式。
- 宣告 [`handles: ["remove"]`](manifest.md#handles) 之後，沒有執行的任務被刪除時也會呼叫這個函式，並有 30 秒的時間。這項宣告適合用來刪除保存在其他地方的內容。

## `AddRequest`

`AddRequest` 是使用者提供的網址或檔案，每次只包含其中一種。

| 屬性 | 型別 | 說明 |
|---|---|---|
| `url` | `string` | 網址 |
| `method`、`headers`、`body`、`proxy`、`fingerprint`、`skipVerify` | | 內容和 [`RequestSpec`](types.md#requestspec) 相同。只包含 [`parameters`](manifest.md#parameters) 列出的項目 |
| `file` | [`PickedFile`](files.md#pickedfile) | 使用者選擇的檔案。有這個屬性時，沒有 `url` 和其他的請求內容 |
| `name` | `string?` | 網頁或插件提供的檔名，或使用者選擇的檔案名稱 |
| `size` | `number?` | 檔案的大小，單位是位元組 |

## `WantedFile`

`WantedFile` 說明一個檔案的優先順序，以及接下來需要的部分。

| 屬性 | 型別 | 說明 |
|---|---|---|
| `path` | `string` | 檔案在任務資料夾裡的位置 |
| `rank` | `number` | 優先程度：`1` 是正在播放，`2` 是接下來要播放，`3` 是使用者要求先下載 |
| `ranges` | `[number, number][]` | 接下來需要的位元組範圍，不包含結束位置，較急的在前。範圍可能包含已經下載的部分，也可能超過檔案結尾 |
| `times` | `[number, number][]` | 以秒表示的相同範圍，使用影片本身的時間。大小未知的檔案應使用這個屬性 |

```js
[{ path: 'a.mp4', rank: 1, ranges: [[3000000, 7194304]], times: [] },
 { path: 'b.mp4', rank: 2, ranges: [[0, 4194304]], times: [] }]
```

## 範例

以下的插件下載被切成多段的檔案，並在完成後合併成一個檔案。

{{file examples/parts/plugin.json}}

{{file examples/parts/engine.js}}
