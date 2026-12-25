---
title: handle
nav: handle
description: 網頁、分頁、檔案、資料夾、任務：App 交給程式的東西，和怎麼變成原生的物件。
---
# handle

App 手上的東西交給程式時，程式拿到的是 handle。每種環境的 handle 和操作都一樣。

```ts
{ kind: string, id: string, … }
```

| `kind` | 操作 | 從哪裡來 |
|---|---|---|
| `page` | `navigate`、`state`、`back`、`forward`、`reload`、`stop`、`evaluate`、`addScript`、`record`、`close` | [`indium.web`](web.md)、[`start.pages`](engine.md#onstart) |
| `tab` | `navigate`、`state`、`back`、`forward`、`reload`、`stop`、`evaluate`、`activate`、`requests`、`close` | [`indium.browser`](browser.md) |
| `file` | `read`、`save` | [使用者選的檔案](types.md#pickedfile) |
| `folder` | `info`、`list`、`read`、`write`、`make`、`move`、`remove` | [`prompt.folder()`](prompt.md#folder) |
| `task` | `add`、`info`、`pause`、`resume` | [`tasks.create()`](tasks.md#create)、[`tasks.handle()`](tasks.md#handle) |
| `subtask` | `pause`、`resume`、`remove` | [`indium.create()`](subtasks.md#create)、[`start.children`](engine.md#onstart) |

操作的名稱是 `<kind>.<操作>`，第一個參數是 `id`：

```json
{ "type": "call", "id": 4, "method": "file.read", "params": { "id": "f_1a2b3c4d", "offset": 0, "length": 65536 } }
```

- `id` 只在這個程式裡有效。程式重新啟動後，從同一個地方再拿一次。
- 東西不見了（網頁關了、使用者收回、硬碟沒接），操作丟出 `InvalidStateError`。
- [代號](types.md#代號) `ref` 不是 handle：沒有操作，只能交回去下載，用一次。

## 變成原生的物件

用不用都可以，效果和上面的操作一樣。

| | JS | WASM | Linux |
|---|---|---|---|
| `page`、`tab`、`task`、`subtask` | 有方法的物件：`page.navigate(url)` | 函式：`page::navigate(id, …)` | JSON |
| `file` | 瀏覽器的 [`File`](https://developer.mozilla.org/docs/Web/API/File) | | |
| `file`、`folder` 掛載 | [`indium.fs.mount(handle)`](fs.md#mount) | [`files.mount(id)`](wasm.md#檔案) | [`mount -t indium`](linux.md#掛載) |

掛載之後就是一般的檔案和資料夾，兩邊寫的東西互相馬上看得到。檔案唯讀；資料夾看使用者給了什麼。

| 操作的錯誤 | 掛載後 |
|---|---|
| `NotFoundError` | `ENOENT` |
| `NotAllowedError`：唯讀 | `EROFS`，WASM 是 `not-permitted` |
| `TypeError`：[放不下的名稱](fs.md#檔名) | `EINVAL`、`EILSEQ`、`ENAMETOOLONG`，WASM 是 `invalid` |
| `InvalidStateError` | `ENXIO`、`ENOENT`、`EIO` |

## `Folder`

使用者選的資料夾，用 [`prompt.folder()`](prompt.md#folder) 拿到。是原本的資料夾，不是複製的。路徑從它算起。

| 屬性 | 型別 | |
|---|---|---|
| `kind`、`id` | `string` | `kind` 是 `folder` |
| `name` | `string` | 例如 `T7 › Movies` |
| `writable` | `boolean` | 可以寫入 |

| 函式 | 回傳 | |
|---|---|---|
| `info()` | `Promise<object>` | 磁碟能放什麼，和 [`indium.fs.info()`](fs.md#info) 一樣 |
| `list(path?)` | `Promise<{ name, folder, size?, modified? }[]>` | 只有這一層。`modified` 是 1970 年起的秒數 |
| `read(path, offset, length)` | `Promise<Uint8Array>` | 一次最多 16 MB。到結尾時比較短，超過結尾是空的 |
| `write(path, data, { offset? }?)` | `Promise<void>` | 不寫 `offset` 是取代整個檔案。自動建立中間的資料夾 |
| `make(path)` | `Promise<void>` | 建立資料夾 |
| `move(from, to)` | `Promise<void>` | 檔案會取代檔案 |
| `remove(path)` | `Promise<void>` | 檔案，或空的資料夾 |

| 丟出 | |
|---|---|
| `NotFoundError` | 不存在 |
| `NotAllowedError` | 只能讀 |
| `InvalidModificationError` | 資料夾不是空的 |
| `TypeError` | 走出資料夾、連結，或磁碟放不下的名稱 |
| `InvalidStateError` | 硬碟沒接，或使用者收回了 |
