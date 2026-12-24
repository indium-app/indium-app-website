---
title: indium.jar
nav: `indium.jar`
description: 登入網站、檢查登入、切換帳號。
---
# `indium.jar`

| | |
|---|---|
| 可用 | 全部 |
| 權限 | [`cookies`](permissions.md)：`managed` |

使用者在 Indium 的登入視窗登入，程式用得到登入，看不到密碼和 cookie。

{{summary}}

## `accounts`

`plugin.json` 的欄位，插件要登入的網站。

| 屬性 | 型別 | |
|---|---|---|
| `id` | `string` | |
| `type` | `'web'` | 一定要寫 |
| `title` | `string?` | |
| `start` | `string` | 登入頁的網址 |
| `doneWhenCookie` | `string?` | 這個 cookie 出現就算完成。別的主機寫成 `api.photos.example:session`。不寫就由使用者按「完成」 |

```json
"accounts": [
  { "id": "site", "type": "web", "title": "相簿會員", "start": "https://photos.example/login", "doneWhenCookie": "session" }
],
"settings": [
  { "name": "login", "title": "帳號", "type": "account", "account": "site" }
]
```

使用登入：

| 用在 | 寫法 |
|---|---|
| [`fetch`](fetch.md) | `credentials: 'jar'` |
| [`RequestSpec`](types.md#requestspec) | `cookies: 'jar'` |
| [`indium.ffmpeg`](media.md) | `credentials: 'jar'` |

## `needsLogin()`

```ts
indium.needsLogin(account?: string, message?: string): Needs
```

從 [`onAdd`](engine.md#onadd) 回傳或丟出，請使用者登入，登入後再問一次。不寫 `account` 是第一個帳號。

Task 用 [`indium.state({ needsLogin: true })`](report.md#state)。內建引擎下載的檔案，請求有 `cookies: 'jar'` 時，收到 401、403 自動處理，[子任務](subtasks.md#登入過期)也是。

## `needsSettings()`

```ts
indium.needsSettings(message?: string): Needs
```

從 [`onAdd`](engine.md#onadd) 回傳或丟出，打開插件的設定頁。

## `has()`

```ts
indium.jar.has(host: string, name: string): Promise<boolean>
```

有沒有這個 cookie。

```js
if (!(await indium.jar.has('photos.example', 'session'))) return indium.needsLogin('site', '這本相簿只有會員能看');
```

## `clear()`

```ts
indium.jar.clear(): Promise<void>
```

登出，清掉全部的 cookie。

## `save()`

```ts
indium.jar.save(name: string): Promise<void>
```

把現在的登入存成一個名字。

## `load()`

```ts
indium.jar.load(name: string): Promise<void>
```

換成存過的登入。

## `remove()`

```ts
indium.jar.remove(name: string): Promise<void>
```

刪掉存過的登入。

## `list()`

```ts
indium.jar.list(): Promise<string[]>
```

存過的登入的名字。
