---
title: 檔案
nav: 檔案
description: 任務的資料夾，和使用者選的檔案、資料夾。
---
# 檔案

| 你拿到 | 你給 |
|---|---|
| 任務的資料夾 | 下載好的檔案。[回報](report.md#files)後使用者才看得到 |
| 守護進程自己的資料夾，會留著 | |
| 使用者選的[檔案](#pickedfile)和[資料夾](#folder) | 寫回那個資料夾的檔案 |

## 怎麼接

| | 任務的資料夾 | 自己的資料夾 | 使用者選的 |
|---|---|---|---|
| [JS](js.md) | [`indium.fs`](#indiumfs)，守護進程是 [`indium.task(id).fs`](daemon.md#task) | `indium.fs` | [`PickedFile`](#pickedfile)、[`Folder`](#folder)，或 [`fs.mount()`](#fsmount) |
| [WASM](wasm.md#檔案) | `/task`，守護進程是 `/tasks/<任務 id>` | `/data` | `files.mount`，在 `/mnt/<id>` |
| [Linux](linux.md#檔案) | `/indium/tasks/<任務 id>` | `/indium/data` | [`mount -t indium`](linux.md#掛載) |

## `indium.fs`

都是同步的。路徑從資料夾算起，超出資料夾丟出 `TypeError`。寫入時自動建立中間的資料夾。

[檔名](#檔名)在 App 裡和磁碟上一模一樣。磁碟放不下的名稱會丟出 `TypeError`，不會幫你改名。

{{summary}}

## `fs.readText()`

```ts
indium.fs.readText(path: string): string | null
```

讀整個檔案。不存在是 `null`。

## `fs.writeText()`

```ts
indium.fs.writeText(path: string, text: string): void
```

寫入文字，取代原本的內容。

## `fs.appendText()`

```ts
indium.fs.appendText(path: string, text: string): void
```

接在檔案後面。

## `fs.readBase64()`

```ts
indium.fs.readBase64(path: string, offset?: number, length?: number): string | null
```

讀二進位的內容。不寫 `offset` 是整個檔案；寫了就要寫 `length`，一次最多 16 MB。不存在是 `null`。

## `fs.writeBase64()`

```ts
indium.fs.writeBase64(path: string, base64: string): void
```

寫入二進位的內容，取代原本的。

## `fs.appendBase64()`

```ts
indium.fs.appendBase64(path: string, base64: string): void
```

接在檔案後面，二進位。

## `fs.size()`

```ts
indium.fs.size(path: string): number | null
```

檔案的位元組數。不存在是 `null`。

## `fs.exists()`

```ts
indium.fs.exists(path: string): boolean
```

檔案或資料夾存不存在。

## `fs.list()`

```ts
indium.fs.list(path?: string): string[]
```

全部的檔案，包括子資料夾裡的。寫了 `path` 就只有那個資料夾裡的。

## `fs.move()`

```ts
indium.fs.move(from: string, to: string): void
```

移動或改名，取代目標。

## `fs.remove()`

```ts
indium.fs.remove(path: string): void
```

刪除檔案或資料夾。不存在也不會有錯誤。

## `fs.mount()`

```ts
indium.fs.mount(handle: PickedFile | Folder): Promise<string>
```

{{call files.mount}}

讓上面的函式讀得到使用者選的[檔案](#pickedfile)或[資料夾](#folder)。回傳它的路徑，例如 `/mnt/f_1a2b3c4d/影片.zip`。

- 檔案只能讀。資料夾看 `writable`，只能讀的寫入時丟出 `NotAllowedError`。
- 使用者的資料夾裡，`remove()` 只刪檔案和空的資料夾，`move()` 不會蓋掉有東西的資料夾，丟出 `InvalidModificationError`。
- 程式結束時自動拿掉。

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

提早拿掉。handle 還能用。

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

資料夾所在的磁碟能放什麼。使用者可以把下載放到外接硬碟，所以每個任務可能不同。

| | |
|---|---|
| `type` | 檔案系統，例如 `apfs`、`exfat`。給人看的 |
| `mode` | `direct`：名稱裡外一樣，放不下就拒絕 |
| `caseSensitive` | `A` 和 `a` 是不同的檔案 |
| `normalized` | 帶重音的字有兩種編碼，都算同一個名稱 |
| `forbidden` | 除了 `/` 以外，名稱不能有的字元 |
| `reserved` | 名稱不能以 `.` 或空白結尾，也不能是 `CON`、`NUL` 這類 Windows 的裝置名稱 |
| `maxName` | 名稱最長幾個 UTF-16 單位 |
| `maxFile` | 一個檔案最多幾個位元組。沒有這一項是沒有限制 |
| `sparse` | 檔案裡的空洞不佔空間 |
| `permissions` | 記得住權限 |

## `PickedFile`

{{call file.read file.save}}

使用者選的檔案，是一種 [handle](types.md#handle)。是 App 複製的一份，任務完成或刪除時才刪掉。[`parameters`](manifest.md#parameters) 要有 `file`。

在 JS 裡就是瀏覽器的 [`File`](https://developer.mozilla.org/docs/Web/API/File)，`slice()`、`stream()`、`text()`、放進 `FormData` 都可以，要用時才讀。大檔案用 `slice()` 或 `stream()`，或[掛載](#fsmount)。

| 屬性 | 型別 | |
|---|---|---|
| `kind`、`id` | `string` | `kind` 是 `file` |
| `name` | `string` | 檔名 |
| `size` | `number` | 位元組 |
| `type` | `string \| null` | MIME 類型 |
| `gone` | `string \| null` | 檔案為什麼沒了，見 [handle](types.md#handle) |
| `read(offset, length)` | `(number, number) => Promise<Uint8Array>` | 讀一段，一次最多 16 MB。到結尾時比較短，超過結尾是空的 |
| `save(path)` | `(string) => Promise<void>` | 複製到任務資料夾。[`onAdd`](engine.md#engineonadd) 裡不能用 |

```js
indium.engine.onAdd(async ({ file }) => {
  const text = await file.text();
  return { name: file.name, files: text.split('\n').filter(Boolean) };
});
```

## `Folder`

{{call folder.info folder.list folder.read folder.write folder.make folder.move folder.remove}}

使用者選的資料夾，用 [`prompt.folder()`](prompt.md#promptfolder) 拿到。是原本的資料夾，不是複製的。路徑從它算起。

| 屬性 | 型別 | |
|---|---|---|
| `kind`、`id` | `string` | `kind` 是 `folder` |
| `name` | `string` | 例如 `T7 › Movies` |
| `writable` | `boolean` | 可以寫入 |

| 函式 | 回傳 | |
|---|---|---|
| `info()` | `Promise<object>` | 磁碟能放什麼，和 [`indium.fs.info()`](#fsinfo) 一樣 |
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

## 檔名

| 磁碟 | 不能有的字元 | 其他 |
|---|---|---|
| iPhone、iPad 裡 | `:` | 不分大小寫 |
| exFAT、FAT 等外接硬碟 | `"`、`*`、`:`、`<`、`>`、`?`、`\|`、`\` | 同上；`reserved`。FAT32 一個檔案最多 4 GB |

名稱來自網頁或使用者時，先照 `info()` 換掉不能用的字元，再用換好的名稱寫檔、[回報](report.md#files)。
