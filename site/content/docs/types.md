---
title: 共用的型別
nav: 共用的型別
description: 多個函式共同使用的型別和概念，包括檔案、請求、任務的內容、引擎、handle、代號和分頁。
---
# 共用的型別

這一頁說明在多個章節裡出現的型別和概念。其他頁面的連結會直接指向對應的項目。

{{summary}}

## `FileSpec`

`FileSpec` 描述一個要下載的檔案，用在 [`onAdd`](engine.md#engineonadd) 的回傳值、[`tasks.create`](tasks.md#taskscreate) 和 [`indium.create`](subtasks.md#create)。

最簡單的寫法是只提供網址。需要指定其他內容時，使用以下屬性的物件：

| 屬性 | 型別 | 說明 |
|---|---|---|
| `request` | `string \| RequestSpec` | 網址或[請求](#requestspec)。屬性名稱也可以寫成 `url` |
| `ref` | `string` | [代號](#代號)，用來取代 `request` |
| `webview` | [`Tab`](browser.md#tab) | 要轉移的[分頁](#分頁)，用來取代 `request`。只能用在 `tasks.create` |
| `name` | `string?` | 檔名，省略時由網址或伺服器決定 |
| `path` | `string?` | 存放檔案的子資料夾 |
| `size` | `number?` | 檔案的大小，單位是位元組 |
| `labels` | `object?` | 插件自己的資料，值必須是字串。之後可以從 [`descriptor.requests`](#taskdescriptor) 取得 |

```js
{ name: '01.jpg', path: '第一章', size: 73400320, request: { url: 'https://cdn.example/1.jpg', headers: { Referer: 'https://photos.example/' } } }
```

## `RequestSpec`

`RequestSpec` 描述一個 HTTP 請求。

| 屬性 | 型別 | 說明 |
|---|---|---|
| `url` | `string` | 網址。在 `onAdd` 裡，相對的網址以使用者貼上的網址為基準 |
| `method` | `string?` | HTTP 方法 |
| `headers` | `object?` | 請求的標頭 |
| `body` | `string?` | 請求的內容 |
| `cookies` | `'jar'?` | 使用插件的[登入](storage.md#登入) |
| `proxy` | `string?` | 使用的代理，支援 `http://`、`https://`、`socks4a://` 和 `socks5h://`，帳號和密碼寫在網址裡。`none` 表示不使用代理。使用 SOCKS 時，由代理查詢網域 |
| `fingerprint` | `string?` | 模仿某個瀏覽器的連線特徵，可以是 `chrome`、`safari`、`firefox` 或 `edge` |
| `skipVerify` | `boolean?` | 是否略過憑證檢查 |

## `TaskDescriptor`

`TaskDescriptor` 描述一個任務要下載的內容，由 [`start.descriptor`](engine.md#engineonstart) 提供。

| 屬性 | 型別 | 說明 |
|---|---|---|
| `requests` | [`RequestSpec[]`](#requestspec) | 每個檔案的請求，順序和 [`start.files`](engine.md#engineonstart) 相同，並包含檔案的 `labels` |
| `input` | `string?` | 使用者貼上的連結，或選擇的檔案名稱 |
| `name` | `string?` | 建議的名稱 |
| `options` | `object` | [`newTask` 和 `taskOptions`](settings.md#位置) 欄位的值 |
| `settings` | `object` | 建立任務時的插件設定 |
| `firewall` | [`FirewallRules[]`](permissions.md#防火牆)`?` | 任務的防火牆規則。有多份時，每一份都放行才能連線 |

## 引擎

引擎是實際執行下載的部分。App 內建多種引擎，插件的 Task 也是一種引擎。

| 引擎 | 下載的內容 | App 在背景時 |
|---|---|---|
| `auto` | 由 App 選擇。[`accepts`](manifest.md#accepts) 最精確的引擎優先，精確程度相同時，選擇能在背景下載的引擎 | |
| `builtin/http` | 一般的檔案。一個任務可以有多個檔案 | 繼續下載 |
| `builtin/hls` | `.m3u8` 和 `.mpd` 串流，存成 MP4 | 繼續下載 |
| `builtin/libcurl` | 使用 `proxy`、`fingerprint` 或 `skipVerify` 的請求。一個任務可以有多個檔案 | |
| `builtin/libtorrent`、`builtin/ed2k` | BitTorrent 和 ed2k。ed2k 的一個任務可以有多個檔案。只包含在完整版 | |
| `builtin/webmse` | 網頁以 MSE 播放的影片。只接受 [`fullscreen`](browser.md#fullscreen) 和 [`mediaSource`](browser.md#mediasource) 事件的 `ref`，不需要指定 `engine` | |
| `self` | 插件自己的 [Task](engine.md) | |
| 插件的 id | 該插件的 Task。需要宣告 [`engines`](permissions.md) 權限，而且不會把登入交給對方 | |

### 內建引擎的選項

內建引擎的選項寫在 [`tasks.create`](tasks.md#taskscreate) 或 [`indium.create`](subtasks.md#create) 的 `options`。以下沒有列出的引擎沒有選項。

`builtin/webmse`：

| 選項 | 型別 | 預設 | 說明 |
|---|---|---|---|
| `from` | `number \| string` | 自動 | 開始的時間，可以是秒數或 `'1:02:03'` 格式的文字。自動時，兩小時以內的影片從頭開始，更長的影片從目前位置的 10 分鐘之前開始 |
| `to` | `number \| string` | 影片結尾 | 結束的時間 |
| `next` | `number \| string` | `4` | 連續錄製的等待秒數。影片播完後，網頁在這段時間內播放的下一支影片也會下載。`0` 表示不等待，`-1` 或 `'inf'` 表示一直等待 |

範圍只適用於一分鐘以上的影片，不會套用到廣告。網站無法提供指定的開始位置時，從它能提供的最早位置開始。直播可以把 `from` 設為 `0`，從能取得的最早位置開始錄製。

`builtin/hls`：

| 選項 | 型別 | 預設 | 說明 |
|---|---|---|---|
| `height` | `number` | 最高 | 畫面高度的上限，例如 `720`。所有版本都超過上限時，使用最低的版本 |

`builtin/libtorrent`：

| 選項 | 型別 | 預設 | 說明 |
|---|---|---|---|
| `downloadLimit`、`uploadLimit` | `number` | `0` | 下載和上傳的速度上限，單位是 KB/s。`0` 表示沒有限制 |
| `sequential` | `boolean` | `false` | 是否依照順序下載 |
| `seeding` | `'default' \| 'on' \| 'off'` | `'default'`，子任務是 `'off'` | 完成後是否做種。`'default'` 依照使用者的設定 |
| `trackers` | `string` | | 額外的 tracker，以空白、逗號或換行分隔，最多 50 個 |

## handle

有些資源由 App 持有，例如網頁、分頁和使用者選擇的檔案。程式取得的是代表它們的 handle，並透過 handle 的函式操作。每種 runtime 的 handle 內容和可以執行的操作都相同。

```ts
{ kind: string, id: string, … }
```

| `kind` | 操作 | 取得的方式 |
|---|---|---|
| `page` | `navigate`、`state`、`back`、`forward`、`reload`、`stop`、`evaluate`、`addScript`、`record`、`close` | [`indium.web`](web.md)、[`start.pages`](engine.md#engineonstart) |
| `tab` | `navigate`、`state`、`back`、`forward`、`reload`、`stop`、`evaluate`、`activate`、`requests`、`close` | [`indium.browser`](browser.md) |
| `file` | `read`、`save` | [使用者選擇的檔案](files.md#pickedfile) |
| `folder` | `info`、`list`、`read`、`write`、`make`、`move`、`remove` | [`prompt.folder()`](prompt.md#promptfolder) |
| `task` | `add`、`info`、`pause`、`resume` | [`tasks.create()`](tasks.md#taskscreate)、[`tasks.handle()`](tasks.md#taskshandle) |
| `subtask` | `pause`、`resume`、`remove` | [`indium.create()`](subtasks.md#create)、[`start.children`](engine.md#engineonstart) |

操作在介面裡的名稱是 `<kind>.<操作>`，第一個參數是 handle 的 `id`：

```json
{ "type": "call", "id": 4, "method": "file.read", "params": { "id": "f_1a2b3c4d", "offset": 0, "length": 65536 } }
```

- `id` 只在目前執行的程式裡有效。程式重新啟動之後，必須以原本的方式重新取得。
- 對象已經不存在時，例如網頁關閉、使用者收回權限或硬碟沒有連接，操作會丟出 `InvalidStateError`。
- App 無法恢復任務的 `page` 或 `file` 時，`start` 仍會提供相同種類的 handle，其他屬性保持不變，並以 `gone` 說明原因。正常時 `gone` 是 `null`。
- [代號](types.md#代號) `ref` 不是 handle。代號沒有可以執行的操作，只能交回 App 下載一次。

各種 runtime 也可以把 handle 轉換成習慣使用的物件，見 [Runtime](runtime.md#handle-和原生物件)。

## 代號

瀏覽器和背景網頁找到可以下載的內容時，會以代號 `ref` 交給程式。代號代表網頁的請求本身，包括 cookie 和 Referer。程式看不到請求的內容，但可以把代號交回 App 下載。

| 來源 | 有效的期間 |
|---|---|
| [`download`](browser.md#download)、[`fullscreen`](browser.md#fullscreen)、[`mediaSource`](browser.md#mediasource) 事件 | 只能使用一次，而且必須在處理函式結束之前。`download` 必須在 5 秒內使用 |
| [`sniff`](browser.md#sniff) 事件、[`Tab.requests()`](browser.md#tab) | 分頁關閉之前 |
| [`PageEvent`](web.md#pageevent) | 只能使用一次，而且必須在處理函式結束之前 |

網頁自己產生的檔案，例如 `blob:` 和表單的回應，只能以代號取得，而且必須單獨放在一個任務裡。

## 分頁

UI 可以把瀏覽器的[分頁](browser.md#tab)轉移給自己的 Task，讓 Task 繼續操作使用者已經打開的網頁：

```js
await indium.tasks.create({ name: tab.title, files: [{ webview: tab }], engine: 'self' });
```

- 轉移之後，分頁屬於任務，不會產生複本。使用者看不到這個分頁，任務結束時分頁也會關閉。任務仍在排隊時，分頁會留在瀏覽器裡。
- 轉移完成時，UI 會收到 [`tabTransferred`](browser.md#tabtransferred) 事件。UI 之後仍然可以使用 `evaluate` 和 `navigate`，但不能使用 `close` 和 `activate`，也不能再次轉移。
- Task 從 [`start.pages`](engine.md#engineonstart) 取得這個分頁，它的 `given` 是 `true`。任務暫停時分頁仍然保留。如果 App 重新啟動過，或使用者在任務排隊時關閉了分頁，`gone` 會說明原因，這時需要重新打開網頁：

```js
indium.engine.onStart(async ({ pages: [page] }) => {
  if (page.gone) page = await indium.web.open(page.url);
  …
});
```

- Task 的 [`parameters`](manifest.md#parameters) 必須包含 `webview`。
