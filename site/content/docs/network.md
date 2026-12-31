---
title: 網路
nav: 網路
description: HTTP、TCP、TLS 和 UDP 連線。程式只能連到宣告過的主機。
---
# 網路

程式可以送出 HTTP 請求，也可以直接使用 TCP、TLS 和 UDP。所有的連線都經過 App 的[防火牆](permissions.md#防火牆)，只能連到插件宣告過的主機。

大部分的插件只需要 `fetch`，它可以使用網站的登入、代理和瀏覽器指紋。需要使用 HTTP 以外的協定，或要接受外部的連線時，才使用 `indium.net`。大檔案應該用[子任務](subtasks.md)下載。

## 串接方式

| runtime | HTTP | TCP、TLS、UDP |
|---|---|---|
| [JS](js.md) | [`fetch`](#fetch) | [`indium.net`](#netconnect) |
| [WASM](wasm.md#連線) | `http.fetch`、`wasi:http` | `wasi:sockets`、`wasi:tls` |
| [Linux](linux.md#防火牆) | `http.fetch`，或由程式自行連線 | 系統的 socket |

登入、代理和指紋只有 `fetch` 和 `http.fetch` 支援。

## 權限

| 連線的種類 | 需要的權限 |
|---|---|
| HTTP | [`network`](permissions.md) |
| TCP、TLS、UDP | [`network`](permissions.md)，以及 [`sockets`](permissions.md) 的 `tcp` 或 `udp`。接受外部的連線時還需要 `listen` |

- 守護進程替任務連線時，應該使用 [`indium.task(id)`](daemon.md#task) 的 `fetch` 和 `net`，讓任務的防火牆規則生效。
- 同時宣告 `sockets` 和登入的插件，[能夠讀取登入的 cookie](storage.md#jarread)。

## 函式

{{summary}}

## `fetch()`

```ts
fetch(input: string | URL | Request, init?: FetchOptions): Promise<Response>
```

{{call http.fetch}}

送出 HTTP 請求。用法和瀏覽器的 `fetch` 相同，但沒有同源限制。`init` 另外支援以下的屬性：

| 屬性 | 型別 | 說明 |
|---|---|---|
| `credentials` | `'jar'` | 使用插件的[登入](storage.md#登入)，並保存回應設定的 cookie。省略時不會送出任何 cookie |
| `proxy`、`fingerprint`、`skipVerify` | | 和 [`RequestSpec`](types.md#requestspec) 的屬性相同 |

**錯誤** 以下的情況會丟出 `TypeError`：沒有權限連到該主機、連線失敗、重新導向的次數太多，或回應超過 64 MB。以 `signal` 中止時丟出 `AbortError`。

App 收到完整的回應之後才會交給程式，因此大檔案應該使用[子任務](subtasks.md)。HTTP 以外的協定使用 [`indium.net`](#netconnect)。

```js
const response = await fetch('https://photos.example/api/me', { credentials: 'jar' });
if (!response.ok) throw new MessageError('伺服器沒有回應。');
const me = await response.json();
```

## `net.connect()`

```ts
indium.net.connect(address: string | { hostname: string; port: number }, options?: SocketOptions): Socket
```

以 TCP 或 TLS 連到一台主機。這個函式遵循 [WinterTC 的 Sockets API](https://sockets-api.proposal.wintertc.org/)，會立即回傳 `Socket`，連線的結果由 `opened` 取得。

**參數** `SocketOptions`

| 屬性 | 型別 | 說明 |
|---|---|---|
| `secureTransport` | `'off' \| 'on' \| 'starttls'` | 是否使用 TLS，預設是 `off`。憑證由系統驗證。`starttls` 表示先建立一般的連線，之後再呼叫 `startTls()` |
| `allowHalfOpen` | `boolean` | 對方停止傳送之後，是否仍然可以繼續傳送。預設是 `false` |
| `sni` | `string` | 用來驗證憑證的名稱，省略時是 `hostname` |
| `alpn` | `string[]` | TLS 協商時提供的應用層協定 |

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

接受外部的 TCP 連線。`hostname` 是監聽的位址，預設是 `0.0.0.0`。省略 `port` 時由系統選擇。

回傳的 `Listener` 有以下的屬性和函式：

| 屬性或函式 | 型別 | 說明 |
|---|---|---|
| `port` | `number` | 監聽的埠 |
| `accept()` | `Promise<Socket>` | 等待下一個連線。被防火牆阻擋的連線不會出現 |
| `close()` | `Promise<void>` | 停止監聽 |

## `net.bind()`

```ts
indium.net.bind(options?: { hostname?: string; port?: number }): Promise<UdpSocket>
```

建立一個 UDP socket。回傳的 `UdpSocket` 有以下的屬性和函式：

| 屬性或函式 | 型別 | 說明 |
|---|---|---|
| `port` | `number` | 使用的埠 |
| `send(data, address)` | `Promise<void>` | 送出一個封包。`data` 是 `Uint8Array` 或文字，`address` 的格式和 `connect` 相同 |
| `receive()` | `Promise<{ data: Uint8Array; address: string; port: number }>` | 等待下一個封包。要接收從未傳送過資料的對象送來的封包，需要 `listen` 權限 |
| `close()` | `Promise<void>` | 關閉 socket |

## `Socket`

一條 TCP 或 TLS 連線。

| 屬性或函式 | 型別 | 說明 |
|---|---|---|
| `opened` | `Promise<{ remoteAddress, localAddress }>` | 連線建立時完成，連線失敗時會拒絕 |
| `closed` | `Promise<void>` | 連線結束時完成 |
| `readable` | `ReadableStream` | 收到的資料，每段是一個 `Uint8Array` |
| `writable` | `WritableStream` | 要傳送的資料，可以是 `Uint8Array` 或文字 |
| `startTls(options?)` | `Socket` | 把連線升級成 TLS。之後應該使用回傳的新 `Socket` |
| `save(path, options?)` | `Promise<number>` | 把收到的資料直接寫入檔案，並回傳寫入的大小 |
| `sendFile(path, options?)` | `Promise<number>` | 傳送檔案的內容，並回傳傳送的大小 |
| `close()` | `Promise<void>` | 關閉連線 |

**`save` 和 `sendFile`** 由 App 直接在連線和檔案之間傳輸，資料不經過程式，適合大檔案。`path` 是 [`indium.fs`](files.md) 資料夾裡的位置。

| `options` | 型別 | 說明 |
|---|---|---|
| `offset` | `number` | 從檔案的哪個位置開始，預設是 0 |
| `length` | `number` | 傳輸的位元組數。省略時傳輸到結束為止 |
| `onProgress` | `(bytes: number) => void` | 接收進度的函式 |

**錯誤**

- `NotAllowedError`：沒有宣告權限，或被防火牆阻擋。
- `NotFoundError`：找不到主機。
- `TimeoutError`：連線逾時。
- `NetworkError`：連線或憑證有問題。
