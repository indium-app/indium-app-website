---
title: 網路
nav: 網路
description: HTTP、TCP、TLS、UDP。只連得到宣告過的主機。
---
# 網路

| 你拿到 | 你給 |
|---|---|
| 回應、收到的資料 | 請求、要送的資料 |
| 連進來的連線 | 要聽的埠 |

## 怎麼接

| | HTTP | TCP、TLS、UDP |
|---|---|---|
| [JS](js.md) | [`fetch`](#fetch) | [`indium.net`](#netconnect) |
| [WASM](wasm.md#連線) | `http.fetch`、`wasi:http` | `wasi:sockets`、`wasi:tls` |
| [Linux](linux.md#防火牆) | `http.fetch`，或程式自己連 | 系統的 socket |

登入、代理、指紋只有 `fetch` 和 `http.fetch` 有。

## 權限

| | |
|---|---|
| HTTP | [`network`](permissions.md) |
| TCP、TLS、UDP | [`network`](permissions.md) 和 [`sockets`](permissions.md)：`tcp`、`udp`，接受連線還要 `listen` |

- 每一條連線都要過[防火牆](permissions.md#防火牆)。
- 守護進程替任務連線時，用 [`indium.task(id)`](daemon.md#task) 的 `fetch` 和 `net`。
- 大檔案用[子任務](subtasks.md)抓。
- 同時宣告 `sockets` 和登入的插件，[看得到登入的 cookie](storage.md#jarread)。

## 函式

{{summary}}

## `fetch()`

```ts
fetch(input: string | URL | Request, init?: FetchOptions): Promise<Response>
```

{{call http.fetch}}

和瀏覽器的一樣，沒有同源限制。`init` 多了這些屬性：

| 屬性 | 型別 | |
|---|---|---|
| `credentials` | `'jar'` | 帶上[登入](storage.md#登入)，回應設定的 cookie 也存起來。不寫就不帶任何 cookie |
| `proxy`、`fingerprint`、`skipVerify` | | 和 [`RequestSpec`](types.md#requestspec) 一樣 |

**錯誤** `TypeError`：沒有權限連那個主機；連線失敗；重新導向太多次；回應超過 64 MB。`signal` 中止時丟出 `AbortError`。

回應收完才交給程式。大檔案用[子任務](subtasks.md)。HTTP 以外的用 [`indium.net`](#netconnect)。

```js
const response = await fetch('https://photos.example/api/me', { credentials: 'jar' });
if (!response.ok) throw new MessageError('伺服器沒有回應。');
const me = await response.json();
```

## `net.connect()`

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

## `net.listen()`

```ts
indium.net.listen(options?: { hostname?: string; port?: number }): Promise<Listener>
```

等別人連進來。`hostname` 是位址，預設 `0.0.0.0`；`port` 不寫由系統挑。

| 屬性 | 型別 | |
|---|---|---|
| `port` | `number` | |
| `accept()` | `Promise<Socket>` | 下一個連線。防火牆擋掉的不會出現 |
| `close()` | `Promise<void>` | |

## `net.bind()`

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

**`save`、`sendFile`** 不經過程式，大檔案用這個。`path` 在 [`indium.fs`](files.md) 的資料夾裡。

| `options` | 型別 | |
|---|---|---|
| `offset` | `number` | 從檔案的哪裡開始，預設 0 |
| `length` | `number` | 多少位元組。不寫就到結束 |
| `onProgress` | `(bytes: number) => void` | |

**錯誤** `NotAllowedError`：沒有宣告，或防火牆擋掉。`NotFoundError`：查不到主機。`TimeoutError`：連不上。`NetworkError`：連線或憑證有問題。
