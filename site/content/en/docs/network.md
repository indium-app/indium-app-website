---
title: Network
nav: Network
description: HTTP, TCP, TLS and UDP connections. Programs can only connect to declared hosts.
---
# Network

Programs can send HTTP requests and can also use TCP, TLS and UDP directly. All connections pass the app's [firewall](permissions.md#firewall) and only reach hosts that the plug-in has declared.

Most plug-ins only need `fetch`, which supports logins, proxies and browser fingerprints. `indium.net` is for protocols other than HTTP and for accepting connections from outside. Large files should be downloaded with [subtasks](subtasks.md).

## Integration

| Runtime | HTTP | TCP, TLS, UDP |
|---|---|---|
| [JS](js.md) | [`fetch`](#fetch) | [`indium.net`](#netconnect) |
| [WASM](wasm.md#connections) | `http.fetch`, `wasi:http` | `wasi:sockets`, `wasi:tls` |
| [Linux](linux.md#firewall) | `http.fetch`, or connections of the program itself | The system's sockets |

Only `fetch` and `http.fetch` support logins, proxies and fingerprints.

## Permissions

| Kind of connection | Required permissions |
|---|---|
| HTTP | [`network`](permissions.md) |
| TCP, TLS, UDP | [`network`](permissions.md), and `tcp` or `udp` in [`sockets`](permissions.md). Accepting connections from outside also needs `listen` |

- When a daemon connects on behalf of a task, it should use `fetch` and `net` of [`indium.task(id)`](daemon.md#task), so that the firewall rules of the task apply.
- A plug-in that declares both `sockets` and logins [can read the cookies of the login](storage.md#jarread).

## Functions

{{summary}}

## `fetch()`

```ts
fetch(input: string | URL | Request, init?: FetchOptions): Promise<Response>
```

{{call http.fetch}}

Sends an HTTP request. It works like `fetch` in a browser, but without the same-origin policy. `init` supports these additional properties:

| Property | Type | Description |
|---|---|---|
| `credentials` | `'jar'` | Uses the plug-in's [login](storage.md#login) and stores cookies that the response sets. Without it, no cookies are sent |
| `proxy`, `fingerprint`, `skipVerify` | | The same as in [`RequestSpec`](types.md#requestspec) |

**Errors** A `TypeError` is thrown in these cases: there is no permission for the host, the connection fails, there are too many redirects, or the response is larger than 64 MB. If the request is cancelled with `signal`, an `AbortError` is thrown.

The app passes the response to the program after it was received completely. Large files should therefore be downloaded with [subtasks](subtasks.md). For protocols other than HTTP, use [`indium.net`](#netconnect).

```js
const response = await fetch('https://photos.example/api/me', { credentials: 'jar' });
if (!response.ok) throw new MessageError('The server does not respond.');
const me = await response.json();
```

## `net.connect()`

```ts
indium.net.connect(address: string | { hostname: string; port: number }, options?: SocketOptions): Socket
```

Connects to a host with TCP or TLS. The function follows the [Sockets API of WinterTC](https://sockets-api.proposal.wintertc.org/). It returns a `Socket` immediately, and `opened` tells the result of the connection.

**Parameter** `SocketOptions`

| Property | Type | Description |
|---|---|---|
| `secureTransport` | `'off' \| 'on' \| 'starttls'` | Whether to use TLS, `off` by default. The system verifies the certificate. `starttls` begins with a plain connection on which `startTls()` is called later |
| `allowHalfOpen` | `boolean` | Whether the program can still send after the other side has stopped sending. The default is `false` |
| `sni` | `string` | The name for verifying the certificate. The default is `hostname` |
| `alpn` | `string[]` | The application protocols offered during the TLS negotiation |

**Return value** A [`Socket`](#socket).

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

Accepts TCP connections from outside. `hostname` is the address to listen on, `0.0.0.0` by default. Without `port`, the system chooses one.

The returned `Listener` has these properties and functions:

| Property or function | Type | Description |
|---|---|---|
| `port` | `number` | The port |
| `accept()` | `Promise<Socket>` | Waits for the next connection. Connections that the firewall blocks do not appear |
| `close()` | `Promise<void>` | Stops listening |

## `net.bind()`

```ts
indium.net.bind(options?: { hostname?: string; port?: number }): Promise<UdpSocket>
```

Creates a UDP socket. The returned `UdpSocket` has these properties and functions:

| Property or function | Type | Description |
|---|---|---|
| `port` | `number` | The port |
| `send(data, address)` | `Promise<void>` | Sends a packet. `data` is a `Uint8Array` or text, and `address` has the format of `connect` |
| `receive()` | `Promise<{ data: Uint8Array; address: string; port: number }>` | Waits for the next packet. Packets from peers to which nothing was sent before need the permission `listen` |
| `close()` | `Promise<void>` | Closes the socket |

## `Socket`

A TCP or TLS connection.

| Property or function | Type | Description |
|---|---|---|
| `opened` | `Promise<{ remoteAddress, localAddress }>` | Fulfilled when the connection is established, rejected when it fails |
| `closed` | `Promise<void>` | Fulfilled when the connection has ended |
| `readable` | `ReadableStream` | The received data, in pieces of `Uint8Array` |
| `writable` | `WritableStream` | The data to send, as `Uint8Array` or text |
| `startTls(options?)` | `Socket` | Upgrades the connection to TLS. The returned `Socket` must be used from then on |
| `save(path, options?)` | `Promise<number>` | Writes the received data directly to a file and returns the size |
| `sendFile(path, options?)` | `Promise<number>` | Sends the content of a file and returns the size |
| `close()` | `Promise<void>` | Closes the connection |

With **`save` and `sendFile`**, the app transfers data between the connection and the file directly, without passing it through the program. This suits large files. `path` is a location in the folder of [`indium.fs`](files.md).

| `options` | Type | Description |
|---|---|---|
| `offset` | `number` | The position in the file at which to begin, 0 by default |
| `length` | `number` | The number of bytes. Without it, the transfer continues to the end |
| `onProgress` | `(bytes: number) => void` | A function that receives the progress |

**Errors**

- `NotAllowedError`: the permission is not declared, or the firewall blocks the connection.
- `NotFoundError`: the host was not found.
- `TimeoutError`: the connection timed out.
- `NetworkError`: there is a problem with the connection or the certificate.
