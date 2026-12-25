---
title: indium.fs
nav: `indium.fs`
description: 讀寫任務資料夾裡的檔案。
---
# `indium.fs`

| | |
|---|---|
| 可用 | Task：任務的資料夾。守護進程：插件的資料夾，任務的用 [`indium.task(id).fs`](daemon.md#task) |

都是同步的。路徑從資料夾算起，超出資料夾丟出 `TypeError`。寫入時自動建立中間的資料夾。

[檔名](#檔名)在 App 裡和磁碟上一模一樣。磁碟放不下的名稱會丟出 `TypeError`，不會幫你改名。

{{summary}}

## `readText()`

```ts
indium.fs.readText(path: string): string | null
```

讀整個檔案。不存在是 `null`。

## `writeText()`

```ts
indium.fs.writeText(path: string, text: string): void
```

寫入文字，取代原本的內容。

## `appendText()`

```ts
indium.fs.appendText(path: string, text: string): void
```

接在檔案後面。

## `readBase64()`

```ts
indium.fs.readBase64(path: string, offset?: number, length?: number): string | null
```

讀二進位的內容。不寫 `offset` 是整個檔案；寫了就要寫 `length`，一次最多 16 MB。不存在是 `null`。

## `writeBase64()`

```ts
indium.fs.writeBase64(path: string, base64: string): void
```

寫入二進位的內容，取代原本的。

## `appendBase64()`

```ts
indium.fs.appendBase64(path: string, base64: string): void
```

接在檔案後面，二進位。

## `size()`

```ts
indium.fs.size(path: string): number | null
```

檔案的位元組數。不存在是 `null`。

## `exists()`

```ts
indium.fs.exists(path: string): boolean
```

檔案或資料夾存不存在。

## `list()`

```ts
indium.fs.list(path?: string): string[]
```

全部的檔案，包括子資料夾裡的。寫了 `path` 就只有那個資料夾裡的。

## `move()`

```ts
indium.fs.move(from: string, to: string): void
```

移動或改名，取代目標。

## `remove()`

```ts
indium.fs.remove(path: string): void
```

刪除檔案或資料夾。不存在也不會有錯誤。

## `mount()`

```ts
indium.fs.mount(handle: PickedFile | Folder): Promise<string>
```

讓上面的函式讀得到使用者選的[檔案](types.md#pickedfile)或[資料夾](handle.md#folder)。回傳它的路徑，例如 `/mnt/f_1a2b3c4d/影片.zip`。

- 檔案只能讀。資料夾看 `writable`，只能讀的寫入時丟出 `NotAllowedError`。
- 使用者的資料夾裡，`remove()` 只刪檔案和空的資料夾，`move()` 不會蓋掉有東西的資料夾，丟出 `InvalidModificationError`。
- 程式結束時自動拿掉。

```js
const folder = await indium.prompt.folder({ title: '字幕放在哪裡' });
const at = await indium.fs.mount(folder);
for (const path of indium.fs.list(at)) indium.log(path, indium.fs.size(path));
```

## `unmount()`

```ts
indium.fs.unmount(handle: PickedFile | Folder): Promise<void>
```

提早拿掉。handle 還能用。

## `info()`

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

## 檔名

| 磁碟 | 不能有的字元 | 其他 |
|---|---|---|
| iPhone、iPad 裡 | `:` | 不分大小寫 |
| exFAT、FAT 等外接硬碟 | `"`、`*`、`:`、`<`、`>`、`?`、`\|`、`\` | 同上；`reserved`。FAT32 一個檔案最多 4 GB |

名稱來自網頁或使用者時，先照 `info()` 換掉不能用的字元，再用換好的名稱寫檔、[回報](report.md#files)。
