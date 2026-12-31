---
title: 資料
nav: 資料
description: 使用者的設定、插件保存的資料和網站的登入。插件的所有程式共用同一份。
---
# 資料

App 替每個插件保存三種資料。插件的 UI、每個 Task 和守護進程看到的都是同一份，因此資料也是程式之間共用內容的方式。

- **設定**是使用者在[插件設定頁](settings.md)填寫的值。程式只能讀取，不能修改。
- **儲存**是程式自己保存的文字，更新插件後仍然保留。
- **登入**是使用者在[登入視窗](settings.md#accounts)登入網站後得到的 cookie。程式連線時可以使用，但不一定能看到內容。

只和某個任務有關的進度不應該放在這裡，而是使用 [`indium.save()`](report.md#save)。

## 串接方式

| runtime | 設定 | 儲存 | 登入 |
|---|---|---|---|
| [JS](js.md) | [`indium.settings`](#settings) | [`indium.storage`](#storageget) | `fetch` 的 [`credentials: 'jar'`](#登入) 和 [`indium.jar`](#jarhas) |
| [WASM](wasm.md) | `context.settings` | `storage.*` | `http.fetch` 的 `credentials` 和 `jar.*` |
| [Linux](linux.md) | [`/indium/settings/<名稱>`](linux.md#設定) 或 `context.settings` | `storage.*`，或寫入 [`/indium/data`](linux.md#檔案) | 和 WASM 相同 |

## 函式

{{summary}}

## `settings`

```ts
indium.settings: { [name: string]: any }
```

{{call context.settings}}

使用者填寫的設定，以欄位的 `name` 取得。

```js
const quality = indium.settings.quality;
```

使用者儲存新的設定時，正在執行的程式會收到 [`settings`](ui.md#settings) 事件。在 Linux 裡，設定也會以[檔案](linux.md#設定)的形式提供。

## 儲存

`indium.storage` 以名稱保存文字，需要 [`storage`](permissions.md) 權限。所有函式都是同步的。其他型別的資料必須先轉換成文字，例如 JSON。更新插件時會保留儲存的內容。

## `storage.get()`

```ts
indium.storage.get(key: string): string | null
```

{{call storage.get}}

讀取一個值。名稱不存在時回傳 `null`。

## `storage.set()`

```ts
indium.storage.set(key: string, value: string): void
```

{{call storage.set}}

保存一個值，並取代同名的舊值。

**錯誤** 發生以下的錯誤時，新的值沒有保存，原本的值仍然存在：

| 丟出的錯誤 | 原因 |
|---|---|
| `QuotaExceededError` | 儲存空間不足 |
| `InvalidStateError` | 目前不能寫入，例如裝置重新開機後尚未解鎖 |

## `storage.remove()`

```ts
indium.storage.remove(key: string): void
```

{{call storage.remove}}

刪除一個值。可能發生的錯誤和 `set()` 相同。

## `storage.keys()`

```ts
indium.storage.keys(): string[]
```

{{call storage.keys}}

取得所有已保存的名稱。

以下的例子把一份清單以 JSON 保存：

```js
const links = JSON.parse(indium.storage.get('links') ?? '[]');
indium.storage.set('links', JSON.stringify([...links, url]));
```

## 登入

使用者在 App 的登入視窗登入網站之後，程式可以在連線時使用這份登入。這項功能需要 [`cookies`](permissions.md) 權限。程式看不到使用者的密碼，能否看到 cookie 的內容則由[宣告的權限](#jarread)決定。

以下的地方可以使用登入：

| 使用的地方 | 寫法 |
|---|---|
| [`fetch`](network.md) | `credentials: 'jar'` |
| [`RequestSpec`](types.md#requestspec) | `cookies: 'jar'` |
| [`indium.ffmpeg`](media.md) | `credentials: 'jar'` |

## `needsLogin()`

```ts
indium.needsLogin(account?: string, message?: string): Needs
```

表示需要登入才能解析連結，用在 [`onAdd`](engine.md#engineonadd)，可以回傳或丟出。App 會打開登入視窗，並在使用者登入後再呼叫一次 `onAdd`。省略 `account` 時使用第一個帳號。

任務執行期間登入過期時，Task 使用 [`indium.state({ needsLogin: true })`](report.md#state)。由內建引擎下載而且請求使用 `cookies: 'jar'` 的檔案，收到狀態 401 或 403 時會自動處理，[子任務](subtasks.md#登入過期)也是如此。

## `needsSettings()`

```ts
indium.needsSettings(message?: string): Needs
```

表示需要先填寫設定，用在 [`onAdd`](engine.md#engineonadd)，可以回傳或丟出。App 會打開插件的設定頁。

## `jar.has()`

```ts
indium.jar.has(host: string, name: string): Promise<boolean>
```

{{call jar.has}}

檢查某個主機的 cookie 是否存在，通常用來判斷使用者是否已經登入。

```js
if (!(await indium.jar.has('photos.example', 'session'))) return indium.needsLogin('site', '這本相簿只有會員能看');
```

## `jar.read()`

```ts
indium.jar.read(url: string): Promise<{ name, value, domain, path, secure, httpOnly, expires }[]>
```

{{call jar.read}}

讀取連線到某個網址時會送出的 cookie。`expires` 是到期時間，以秒表示。瀏覽器關閉就失效的 cookie 是 `null`。

能否讀取由插件宣告的權限決定：

| 宣告的權限 | 結果 |
|---|---|
| 只有 `cookies: "managed"` | 可以使用登入，但看不到 cookie |
| 只有 `sockets` | 沒有登入可以使用 |
| `cookies: "managed"` 和 `sockets` | 可以讀取。能夠自行連線的程式，App 無法控制它送出的內容，因此安裝時會向使用者說明插件可以「讀取登入資料」 |
| `cookies: "read"` | 可以讀取 |

`sockets` 寫在任何一個區段都適用。程式只能讀取[所在區段宣告的網站](permissions.md)的 cookie，讀取其他網站時會丟出 `NotAllowedError`。

## `jar.clear()`

```ts
indium.jar.clear(): Promise<void>
```

{{call jar.clear}}

清除插件的所有 cookie，等同登出。

## `jar.save()`

```ts
indium.jar.save(name: string): Promise<void>
```

{{call jar.save}}

以指定的名稱保存目前的登入，讓插件可以在多個帳號之間切換。

## `jar.load()`

```ts
indium.jar.load(name: string): Promise<void>
```

{{call jar.load}}

切換到先前保存的登入。

## `jar.remove()`

```ts
indium.jar.remove(name: string): Promise<void>
```

{{call jar.remove}}

刪除先前保存的登入。

## `jar.list()`

```ts
indium.jar.list(): Promise<string[]>
```

{{call jar.list}}

取得所有已保存登入的名稱。
