---
title: fetch
nav: `fetch`
description: 連線。和瀏覽器的 fetch 一樣，多了登入、代理和指紋。
---
# `fetch()`

```ts
fetch(input: string | URL | Request, init?: FetchOptions): Promise<Response>
```

| | |
|---|---|
| 可用 | 全部。守護進程替任務連線時用 [`indium.task(id).fetch`](daemon.md#task) |
| 權限 | [`network`](permissions.md) |

和瀏覽器的一樣，沒有同源限制。`init` 多了這些屬性：

| 屬性 | 型別 | |
|---|---|---|
| `credentials` | `'jar'` | 帶上[登入](accounts.md)，回應設定的 cookie 也存起來。不寫就不帶任何 cookie |
| `proxy`、`fingerprint`、`skipVerify` | | 和 [`RequestSpec`](types.md#requestspec) 一樣 |

**錯誤** `TypeError`：沒有權限連那個主機；連線失敗；重新導向太多次；回應超過 64 MB。`signal` 中止時丟出 `AbortError`。

回應收完才交給程式。大檔案用[子任務](subtasks.md)。HTTP 以外的用 [`indium.net`](net.md)。

```js
const response = await fetch('https://photos.example/api/me', { credentials: 'jar' });
if (!response.ok) throw new MessageError('伺服器沒有回應。');
const me = await response.json();
```
