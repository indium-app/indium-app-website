---
title: 檔案
nav: 檔案
description: 任務的資料夾、守護進程自己的資料夾，以及使用者選擇的檔案和資料夾。
---
# 檔案

程式可以存取三種位置的檔案：

- **任務的資料夾**存放這個任務下載的檔案。程式[回報](report.md#files)之後，使用者才會看到這些檔案。
- **自己的資料夾**只有守護進程才有，用來存放不屬於任何任務的檔案。程式結束之後內容仍然保留。
- **使用者選擇的[檔案](#pickedfile)和[資料夾](#folder)**必須經過使用者選擇才能存取。資料夾可以授權寫入。

程式不能存取裝置上的其他檔案。

## 串接方式

| runtime | 任務的資料夾 | 自己的資料夾 | 使用者選擇的檔案和資料夾 |
|---|---|---|---|
| [JS](js.md) | [`indium.fs`](#indiumfs)，守護進程使用 [`indium.task(id).fs`](daemon.md#task) | `indium.fs` | [`PickedFile`](#pickedfile)、[`Folder`](#folder)，或用 [`fs.mount()`](#fsmount) 掛載 |
| [WASM](wasm.md#檔案) | `/task`，守護進程是 `/tasks/<任務 id>` | `/data` | 用 `files.mount` 掛載到 `/mnt/<id>` |
| [Linux](linux.md#檔案) | `/indium/tasks/<任務 id>` | `/indium/data` | 用 [`mount -t indium`](linux.md#掛載) 掛載 |

## `indium.fs`

`indium.fs` 是 JavaScript 存取資料夾的函式。所有函式都是同步的。路徑以資料夾為起點，指向資料夾外的路徑會丟出 `TypeError`。寫入檔案時，會自動建立中間的資料夾。

[檔名](#檔名)在 App 裡和磁碟上完全相同。磁碟不支援的名稱會丟出 `TypeError`，App 不會自動更改名稱。

{{summary}}

## `fs.readText()`

```ts
indium.fs.readText(path: string): string | null
```

以文字讀取整個檔案。檔案不存在時回傳 `null`。

## `fs.writeText()`

```ts
indium.fs.writeText(path: string, text: string): void
```

把文字寫入檔案，並取代原本的內容。

## `fs.appendText()`

```ts
indium.fs.appendText(path: string, text: string): void
```

把文字加到檔案的結尾。

## `fs.readBase64()`

```ts
indium.fs.readBase64(path: string, offset?: number, length?: number): string | null
```

讀取二進位的內容，並以 base64 回傳。省略 `offset` 時讀取整個檔案。提供 `offset` 時必須同時提供 `length`，一次最多讀取 16 MB。檔案不存在時回傳 `null`。

## `fs.writeBase64()`

```ts
indium.fs.writeBase64(path: string, base64: string): void
```

把以 base64 表示的二進位內容寫入檔案，並取代原本的內容。

## `fs.appendBase64()`

```ts
indium.fs.appendBase64(path: string, base64: string): void
```

把以 base64 表示的二進位內容加到檔案的結尾。

## `fs.size()`

```ts
indium.fs.size(path: string): number | null
```

取得檔案的大小，單位是位元組。檔案不存在時回傳 `null`。

## `fs.exists()`

```ts
indium.fs.exists(path: string): boolean
```

檢查檔案或資料夾是否存在。

## `fs.list()`

```ts
indium.fs.list(path?: string): string[]
```

列出所有的檔案，包括子資料夾裡的檔案。提供 `path` 時，只列出該資料夾的內容。

## `fs.move()`

```ts
indium.fs.move(from: string, to: string): void
```

移動檔案或更改名稱。目標已經存在時會被取代。

## `fs.remove()`

```ts
indium.fs.remove(path: string): void
```

刪除檔案或資料夾。目標不存在時不會發生錯誤。

## `fs.mount()`

```ts
indium.fs.mount(handle: PickedFile | Folder): Promise<string>
```

{{call files.mount}}

掛載使用者選擇的[檔案](#pickedfile)或[資料夾](#folder)，讓 `indium.fs` 的其他函式可以存取。回傳值是掛載後的路徑，例如 `/mnt/f_1a2b3c4d/影片.zip`。

- 檔案只能讀取。資料夾能否寫入由 `writable` 決定，寫入唯讀的資料夾時會丟出 `NotAllowedError`。
- 在使用者的資料夾裡，`remove()` 只能刪除檔案和空的資料夾，`move()` 不會取代有內容的資料夾。違反時會丟出 `InvalidModificationError`。
- 程式結束時會自動卸載。

```js
const folder = await indium.prompt.folder({ title: '字幕放在哪裡' });
const at = await indium.fs.mount(folder);
for (const path of indium.fs.list(at)) indium.log(path, indium.fs.size(path));
```

## `fs.unmount()`

```ts
indium.fs.unmount(handle: PickedFile | Folder): Promise<void>
```

{{call files.unmount}}

提早卸載檔案或資料夾。handle 本身仍然可以使用。

## `fs.info()`

```ts
indium.fs.info(): {
  type: string
  mode: 'direct'
  caseSensitive: boolean
  normalized: boolean
  names: 'utf8'
  forbidden: string
  reserved: boolean
  maxName: number
  maxFile?: number
  sparse: boolean
  permissions: boolean
}
```

{{call files.info}}

取得資料夾所在磁碟的特性，例如支援哪些檔名。使用者可以把下載的檔案放在外接硬碟，所以每個任務的結果可能不同。

| 屬性 | 說明 |
|---|---|
| `type` | 檔案系統的名稱，例如 `apfs`、`exfat`。只適合用來顯示 |
| `mode` | 處理檔名的方式。`direct` 表示名稱在 App 裡和磁碟上相同，磁碟不支援的名稱會被拒絕 |
| `caseSensitive` | 是否區分大小寫，也就是 `A` 和 `a` 是不同的檔案 |
| `normalized` | 帶有重音符號的字元有兩種編碼方式，值是 `true` 時，兩種編碼視為相同的名稱 |
| `names` | 名稱的編碼，`utf8` 表示必須是 UTF-8 |
| `forbidden` | 除了 `/` 以外，名稱不能包含的字元 |
| `reserved` | 值是 `true` 時，名稱不能以 `.` 或空白結尾，也不能是 `CON`、`NUL` 等 Windows 的裝置名稱 |
| `maxName` | 名稱的最大長度，單位是 UTF-16 的編碼單位 |
| `maxFile` | 一個檔案的最大位元組數。沒有這個屬性時表示沒有限制 |
| `sparse` | 檔案裡沒有寫入的部分是否不佔用空間 |
| `permissions` | 是否能保存檔案的權限 |

## `PickedFile`

{{call file.read file.save}}

使用者選擇的檔案，是一種 [handle](types.md#handle)。App 會複製一份檔案，直到任務完成或刪除時才移除。插件必須在 [`parameters`](manifest.md#parameters) 宣告 `file`。

在 JavaScript 裡，它就是瀏覽器的 [`File`](https://developer.mozilla.org/docs/Web/API/File) 物件，可以使用 `slice()`、`stream()`、`text()`，也可以放進 `FormData`。內容在需要時才會讀取。讀取大檔案時，應該使用 `slice()`、`stream()` 或[掛載](#fsmount)。

| 屬性或函式 | 型別 | 說明 |
|---|---|---|
| `kind`、`id` | `string` | 種類和識別名稱。`kind` 是 `file` |
| `name` | `string` | 檔名 |
| `size` | `number` | 檔案的大小，單位是位元組 |
| `type` | `string \| null` | MIME 類型 |
| `gone` | `string \| null` | 檔案無法使用的原因，見 [handle](types.md#handle) |
| `read(offset, length)` | `(number, number) => Promise<Uint8Array>` | 讀取一段內容，一次最多 16 MB。接近結尾時，回傳的內容會比較短；超過結尾時，回傳空的內容 |
| `save(path)` | `(string) => Promise<void>` | 把檔案複製到任務資料夾。不能在 [`onAdd`](engine.md#engineonadd) 裡使用 |

```js
indium.engine.onAdd(async ({ file }) => {
  const text = await file.text();
  return { name: file.name, files: text.split('\n').filter(Boolean) };
});
```

## `Folder`

{{call folder.info folder.list folder.read folder.write folder.make folder.move folder.remove}}

使用者選擇的資料夾，由 [`prompt.folder()`](prompt.md#promptfolder) 取得。這是原本的資料夾，不是複製的版本，因此修改會直接影響使用者的檔案。路徑以這個資料夾為起點。

| 屬性 | 型別 | 說明 |
|---|---|---|
| `kind`、`id` | `string` | 種類和識別名稱。`kind` 是 `folder` |
| `name` | `string` | 顯示用的名稱，例如 `T7 › Movies` |
| `writable` | `boolean` | 是否可以寫入 |

| 函式 | 回傳 | 說明 |
|---|---|---|
| `info()` | `Promise<object>` | 取得磁碟的特性，內容和 [`indium.fs.info()`](#fsinfo) 相同 |
| `list(path?)` | `Promise<{ name, folder, size?, modified? }[]>` | 列出一個資料夾的內容，不包括子資料夾裡的檔案。`modified` 是修改時間，以 1970 年起的秒數表示 |
| `read(path, offset, length)` | `Promise<Uint8Array>` | 讀取一段內容，一次最多 16 MB。接近結尾時，回傳的內容會比較短；超過結尾時，回傳空的內容 |
| `write(path, data, { offset? }?)` | `Promise<void>` | 寫入內容，並自動建立中間的資料夾。省略 `offset` 時取代整個檔案 |
| `make(path)` | `Promise<void>` | 建立資料夾 |
| `move(from, to)` | `Promise<void>` | 移動或更改名稱。目標是檔案時會被取代 |
| `remove(path)` | `Promise<void>` | 刪除檔案或空的資料夾 |

這些函式可能丟出以下的錯誤：

| 丟出的錯誤 | 原因 |
|---|---|
| `NotFoundError` | 檔案或資料夾不存在 |
| `NotAllowedError` | 資料夾是唯讀的 |
| `InvalidModificationError` | 資料夾不是空的 |
| `TypeError` | 路徑指向資料夾之外、目標是連結，或磁碟不支援這個名稱 |
| `InvalidStateError` | 硬碟沒有連接，或使用者已經收回權限 |

## 檔名

每種磁碟支援的檔名不同：

| 磁碟 | 不能使用的字元 | 其他限制 |
|---|---|---|
| iPhone 和 iPad 的內部儲存空間 | `:` | 不區分大小寫 |
| exFAT、FAT 等外接硬碟 | `"`、`*`、`:`、`<`、`>`、`?`、`\|`、`\` | 不區分大小寫，並適用 `reserved` 的限制。FAT32 的一個檔案最多 4 GB |

檔名來自網頁或使用者時，應該先依照 `info()` 取代不能使用的字元，再以取代後的名稱寫入檔案和[回報](report.md#files)。
