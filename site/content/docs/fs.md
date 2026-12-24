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
indium.fs.list(): string[]
```

全部的檔案，包括子資料夾裡的。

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
