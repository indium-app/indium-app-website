---
title: indium.net
nav: `indium.net`
description: 底層連線：TCP、TLS、UDP，直接存成檔案。
---
# `indium.net`

| | |
|---|---|
| 可用 | 全部。守護進程替任務連線時用 [`indium.task(id).net`](daemon.md#task) |
| 權限 | [`sockets`](permissions.md)：`tcp`、`udp`，接受連線還要 `listen`。連到哪裡照 [`network`](permissions.md) 和防火牆 |

HTTP 用 [`fetch`](fetch.md)。同時宣告 `sockets` 和登入的插件，[看得到登入的 cookie](accounts.md#read)。

{{summary}}

## `connect()`

```ts
indium.net.connect(address: string | { hostname: string; port: number }, options?: SocketOptions): Socket
```

連到一台主機。和 [WinterTC 的 Sockets API](https://sockets-api.proposal.wintertc.org/) 一樣，馬上回傳，連線結果看 `opened`。

**參數** `SocketOptions`

| 屬性 | 型別 | |
|---|---|---|
| `secureTransport` | `'off' \| 'on' \| 'starttls'` | 要不要 TLS，預設 `off`。憑證由系統判斷。`starttls` 是之後再用 `startTls()` |
| `allowHalfOpen` | `boolean` | 對方不再送時，自己還能送。預設 `false` |
| `sni` | `string` | 憑證上的名稱，不寫是 `hostname` |
| `alpn` | `string[]` | |

**回傳** [`Socket`](#socket)。

```js
const socket = indium.net.connect('irc.example.com:6697', { secureTransport: 'on' });
const writer = socket.writable.getWriter();
await writer.write('NICK indium\r\n');
for await (const chunk of socket.readable) indium.log(new TextDecoder().decode(chunk));
```

## `listen()`

```ts
indium.net.listen(options?: { hostname?: string; port?: number }): Promise<Listener>
```

等別人連進來。`hostname` 是位址，預設 `0.0.0.0`；`port` 不寫由系統挑。

| 屬性 | 型別 | |
|---|---|---|
| `port` | `number` | |
| `accept()` | `Promise<Socket>` | 下一個連線。防火牆擋掉的不會出現 |
| `close()` | `Promise<void>` | |

## `bind()`

```ts
indium.net.bind(options?: { hostname?: string; port?: number }): Promise<UdpSocket>
```

UDP。

| 屬性 | 型別 | |
|---|---|---|
| `port` | `number` | |
| `send(data, address)` | `Promise<void>` | `data` 是 `Uint8Array` 或文字，`address` 和 `connect` 的一樣 |
| `receive()` | `Promise<{ data: Uint8Array; address: string; port: number }>` | 下一個封包。沒送過東西給它的對象，要有 `listen` 才收得到 |
| `close()` | `Promise<void>` | |

## `Socket`

| 屬性 | 型別 | |
|---|---|---|
| `opened` | `Promise<{ remoteAddress, localAddress }>` | 連上了，或失敗 |
| `closed` | `Promise<void>` | 結束了 |
| `readable` | `ReadableStream` | 收到的 `Uint8Array` |
| `writable` | `WritableStream` | 要送的 `Uint8Array` 或文字 |
| `startTls(options?)` | `Socket` | 改成 TLS，之後用新的 `Socket` |
| `save(path, options?)` | `Promise<number>` | 收到的直接寫進檔案，回傳大小 |
| `sendFile(path, options?)` | `Promise<number>` | 把檔案送出去 |
| `close()` | `Promise<void>` | |

**`save`、`sendFile`** 不經過程式，大檔案用這個。`path` 在 [`indium.fs`](fs.md) 的資料夾裡。

| `options` | 型別 | |
|---|---|---|
| `offset` | `number` | 從檔案的哪裡開始，預設 0 |
| `length` | `number` | 多少位元組。不寫就到結束 |
| `onProgress` | `(bytes: number) => void` | |

**錯誤** `NotAllowedError`：沒有宣告，或防火牆擋掉。`NotFoundError`：查不到主機。`TimeoutError`：連不上。`NetworkError`：連線或憑證有問題。
