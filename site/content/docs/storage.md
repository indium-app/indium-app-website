---
title: 資料
nav: 資料
description: 設定、儲存、登入。UI 和每個 Task 看到同一份。
---
# 資料

| | 你拿到 | 你給 |
|---|---|---|
| 設定 | 使用者在[插件設定頁](settings.md)填的值，唯讀 | |
| 儲存 | 上次存的文字 | 要記住的文字 |
| 登入 | 使用者在[登入視窗](settings.md#accounts)登入後，連線時能帶上 | |

## 怎麼接

| | 設定 | 儲存 | 登入 |
|---|---|---|---|
| [JS](js.md) | [`indium.settings`](#settings) | [`indium.storage`](#storageget) | `fetch` 的 [`credentials: 'jar'`](#登入)、[`indium.jar`](#jarhas) |
| [WASM](wasm.md) | `context.settings` | `storage.*` | `http.fetch` 的 `credentials`、`jar.*` |
| [Linux](linux.md) | [`/indium/settings/<名稱>`](linux.md#設定)、`context.settings` | `storage.*`，或寫在 [`/indium/data`](linux.md#檔案) | 和 WASM 一樣 |

一個任務自己的進度不要放這裡，用 [`indium.save()`](report.md#save)。

## 函式

{{summary}}

## `settings`

```ts
indium.settings: { [name: string]: any }
```

{{call context.settings}}

使用者填的值。

```js
const quality = indium.settings.quality;
```

使用者存了新的設定，正在跑的程式從 [`settings`](ui.md#settings) 事件知道。Linux 另外有[檔案](linux.md#設定)。

## 儲存

權限 [`storage`](permissions.md)。都是同步的。只存文字，其他的自己轉成 JSON。更新插件時會留著。

## `storage.get()`

```ts
indium.storage.get(key: string): string | null
```

{{call storage.get}}

讀一個值。沒有是 `null`。

## `storage.set()`

```ts
indium.storage.set(key: string, value: string): void
```

{{call storage.set}}

存一個值。

**錯誤** 沒有存進去，原本的值還在：

| | |
|---|---|
| `QuotaExceededError` | 空間不夠 |
| `InvalidStateError` | 現在不能寫入，例如手機重開機後還沒解鎖 |

## `storage.remove()`

```ts
indium.storage.remove(key: string): void
```

{{call storage.remove}}

刪掉一個值。錯誤同 `set()`。

## `storage.keys()`

```ts
indium.storage.keys(): string[]
```

{{call storage.keys}}

全部的名稱。

```js
const links = JSON.parse(indium.storage.get('links') ?? '[]');
indium.storage.set('links', JSON.stringify([...links, url]));
```

## 登入

權限 [`cookies`](permissions.md)。使用者在 App 的登入視窗登入，你用得到登入，看不到密碼。看不看得到 cookie，要看[權限](#jarread)。

| 用在 | 寫法 |
|---|---|
| [`fetch`](network.md) | `credentials: 'jar'` |
| [`RequestSpec`](types.md#requestspec) | `cookies: 'jar'` |
| [`indium.ffmpeg`](media.md) | `credentials: 'jar'` |

## `needsLogin()`

```ts
indium.needsLogin(account?: string, message?: string): Needs
```

從 [`onAdd`](engine.md#engineonadd) 回傳或丟出，請使用者登入，登入後再問一次。不寫 `account` 是第一個帳號。

Task 用 [`indium.state({ needsLogin: true })`](report.md#state)。內建引擎下載的檔案，請求有 `cookies: 'jar'` 時，收到 401、403 自動處理，[子任務](subtasks.md#登入過期)也是。

## `needsSettings()`

```ts
indium.needsSettings(message?: string): Needs
```

從 [`onAdd`](engine.md#engineonadd) 回傳或丟出，打開插件的設定頁。

## `jar.has()`

```ts
indium.jar.has(host: string, name: string): Promise<boolean>
```

{{call jar.has}}

有沒有這個 cookie。

```js
if (!(await indium.jar.has('photos.example', 'session'))) return indium.needsLogin('site', '這本相簿只有會員能看');
```

## `jar.read()`

```ts
indium.jar.read(url: string): Promise<{ name, value, domain, path, secure, httpOnly, expires }[]>
```

{{call jar.read}}

會送給這個網址的 cookie。`expires` 是秒數，瀏覽器關掉就失效的是 `null`。

| 插件宣告 | |
|---|---|
| 只有 `cookies: "managed"` | 用得到登入，看不到 cookie |
| 只有 `sockets` | 沒有登入 |
| `cookies: "managed"` 和 `sockets` | 看得到。自己能連線的程式，App 管不到它送出什麼，所以安裝時會告訴使用者「讀取登入資料」 |
| `cookies: "read"` | 看得到 |

`sockets` 寫在哪一區都算。只看得到[這一區宣告的網站](permissions.md)，其他的丟出 `NotAllowedError`。

## `jar.clear()`

```ts
indium.jar.clear(): Promise<void>
```

{{call jar.clear}}

登出，清掉全部的 cookie。

## `jar.save()`

```ts
indium.jar.save(name: string): Promise<void>
```

{{call jar.save}}

把現在的登入存成一個名字。

## `jar.load()`

```ts
indium.jar.load(name: string): Promise<void>
```

{{call jar.load}}

換成存過的登入。

## `jar.remove()`

```ts
indium.jar.remove(name: string): Promise<void>
```

{{call jar.remove}}

刪掉存過的登入。

## `jar.list()`

```ts
indium.jar.list(): Promise<string[]>
```

{{call jar.list}}

存過的登入的名字。
