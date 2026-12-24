---
title: indium.storage
nav: `indium.storage`
description: 插件的儲存空間，名稱對文字。
---
# `indium.storage`

| | |
|---|---|
| 可用 | 全部，共用同一份 |
| 權限 | [`storage`](permissions.md) |

都是同步的。只存文字，其他的自己轉成 JSON。更新插件時會留著。

{{summary}}

## `get()`

```ts
indium.storage.get(key: string): string | null
```

讀一個值。沒有是 `null`。

## `set()`

```ts
indium.storage.set(key: string, value: string): void
```

存一個值。

## `remove()`

```ts
indium.storage.remove(key: string): void
```

刪掉一個值。

## `keys()`

```ts
indium.storage.keys(): string[]
```

全部的名稱。

```js
const links = JSON.parse(indium.storage.get('links') ?? '[]');
indium.storage.set('links', JSON.stringify([...links, url]));
```
