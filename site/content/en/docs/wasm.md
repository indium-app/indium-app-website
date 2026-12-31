---
title: WASM
nav: WASM
description: Programs written as components of WASI 0.3, in Rust, Go or another language.
---
# WASM

WASM suits plug-ins that need heavy computation or can use existing libraries in Rust or Go. The program is compiled to a WebAssembly component. It exports the functions that the app calls and imports the functions that the app provides.

| Item | Content |
|---|---|
| Programs that can be written | [Task](engine.md), [daemon](daemon.md) |
| Declaration | `env: "wasm"` and `entry` |
| Format | A component of WASI 0.3. Interfaces of 0.2 can be used in it as well |
| Memory limit | 1 GB |
| Log | stdout, stderr and `log.write` |

On iOS, WASM is interpreted and much slower than on a computer. WASM programs cannot use threads.

## Communicating with the app

1. Copy [`indium.wit`](https://github.com/HuJK/indium-download-manager/blob/main/Wasm/wit/indium.wit) into the folder `wit/` of the project and generate the types from it.
2. Choose a world: `task-program` for a task, `daemon-program` for a daemon.
3. Implement [every function](runtime.md#functions-the-app-calls) that the world requires. The app calls these functions. Functions that are not needed stay empty.
4. Use the [imported functions](runtime.md#functions-the-program-calls) to do the work.
5. Compile the program, put the `.wasm` file into the plug-in's folder and enter its name in `entry`.

## Example

This plug-in does the same as [the first plug-in](start.md) and is written in Rust:

{{file examples/hello-wasm/plugin.json}}

{{file examples/hello-wasm/Cargo.toml}}

{{file examples/hello-wasm/src/lib.rs}}

These commands compile it:

```sh
rustup target add wasm32-wasip3
cargo build --release --target wasm32-wasip3
cp target/wasm32-wasip3/release/hello.wasm .
```

`Samples/indium-plugin-unpack` in the app's source code is a more complete example. For a published plug-in, others must be able to compile exactly the same file, see [Plug-ins that need a build](publish.md#plug-ins-that-need-a-build).

## Go

Go programs are compiled with [`componentize-go`](https://github.com/bytecodealliance/componentize-go), which needs Go 1.27.1 or later:

```sh
componentize-go -d wit -w task-program bindings
componentize-go -d wit -w task-program build -o plugin.wasm
```

The functions that the app calls belong in the package `export_indium_plugin_engine`. A daemon also needs `export_indium_plugin_daemon`. Go does not contain the necessary changes yet, so `componentize-go` downloads a modified Go when it runs for the first time.

```go
package export_indium_plugin_engine

import (
	"os"

	. "go.bytecodealliance.org/pkg/wit/types"
	. "wit_component/indium_plugin_engine"
	"wit_component/indium_plugin_report"
)

type Done = Result[Unit, Error]

func Add(Offer, []Tuple2[string, Any]) Result[Answer, Error] {
	return Ok[Answer, Error](MakeAnswerAsIs())
}

func Start(begin Begin) (out Done) {
	os.WriteFile(begin.Folder+"/hello.txt", []byte("hello"), 0o644)
	indium_plugin_report.State(begin.Task, indium_plugin_report.MakeTaskStatusCompleted())
	return
}

// Update, Child, Page, Priority, Stop, Settings: functions that are not needed stay empty
```

Go has these limits:

- A function that the app calls ends when all goroutines have stopped and none of them is waiting for the app. `Start` can therefore not wait for another event. The function that handles that event has to continue the work.
- `time.Sleep` has the same effect and makes the task fail. Use `WaitFor` of `wasi:clocks/monotonic-clock@0.3.0` instead.
- The package `net` cannot connect. Use `http.Fetch` or `wasi:sockets@0.3.0` instead.
- Data that the app returns keeps occupying memory. This is a current problem of `componentize-go`. Programs that use `http.Fetch`, `file.Read` or `crypto` a lot can free the memory with `Unpin()` of `go.bytecodealliance.org/pkg/wit/runtime`. `Unpin()` must not be called while another goroutine is waiting for an answer of the app.

## Execution

- The functions of a program only take turns at `await`. A long computation must yield regularly, or the program cannot receive `stop`. Rust uses `wit_bindgen::yield_async().await`, Go uses `async.Yield()`.
- If a program has not ended 5 seconds after `stop`, the app terminates it.
- If a program crashes or panics, the task fails, and the reason is written to the log.

## Files

Programs access these folders with ordinary file functions:

| Path | Content |
|---|---|
| `/task` | The folder of the task. It does not exist yet during `add` |
| `/data` | The own folder of a daemon. Its content is always kept |
| `/tasks/<task id>` | The folders of a daemon's tasks. They only exist while the task is running |
| `/mnt/<id of the handle>` | Mounted [handles](types.md#handle) |

`begin.folder` is the location of the task's folder.

`files.mount(id)` mounts a file or folder that the user chose and returns the path. After that, `std::fs` or `os` can read and write it. The path of a mounted file is `/mnt/<id>/<file name>`. `files.unmount(id)` unmounts it early.

```rust
let folder = prompt::folder(Some(task), false, false, question).await?.unwrap();
let at = files::mount(folder.id).await?;
for entry in std::fs::read_dir(&at)? { … }
```

A name that the disk [does not support](files.md#file-names) results in the error `invalid`. `files.info` tells what the disk supports. Links cannot be created; the error is `not-permitted`.

## Encryption

```wit
digest: func(hash: string, data: list<u8>) -> result<list<u8>, error>;
hmac: func(hash: string, key: list<u8>, data: list<u8>) -> result<list<u8>, error>;
encrypt: func(cipher: cipher, data: list<u8>) -> result<list<u8>, error>;
decrypt: func(cipher: cipher, data: list<u8>) -> result<list<u8>, error>;
```

For `crypto` in the [interface](runtime.md), the app uses special instructions of the CPU. A library inside the program is interpreted and several hundred times slower, so these functions should be preferred.

| Field of `cipher` | Description |
|---|---|
| `name` | The algorithm: `AES-CBC` (with PKCS #7 padding), `AES-CTR` or `AES-GCM` (the last 16 bytes are the tag) |
| `key` | The key: 16, 24 or 32 bytes |
| `iv` | The initialization vector: 16 bytes, for `AES-GCM` at least 12 bytes. For `AES-CTR`, it is the first value of the counter |
| `counter-length` | The number of bits of the counter of `AES-CTR`, 128 by default |
| `additional-data` | Data that `AES-GCM` authenticates as well |

`hash` is `SHA-1`, `SHA-256`, `SHA-384` or `SHA-512`. If decryption fails, the name of the error is `OperationError`.

```rust
use indium::plugin::crypto::{Cipher, decrypt};

let cipher = Cipher { name: "AES-CBC".into(), key, iv, counter_length: None, additional_data: None };
let plain = decrypt(&cipher, &data)?;
```

## Connections

| Interface | Description |
|---|---|
| `http.fetch` | The same as [`fetch`](network.md) in JavaScript, with logins, proxies and fingerprints |
| `wasi:http` | The standard HTTP client, 0.2 and 0.3 |
| `wasi:sockets` | Low-level connections, 0.2 and 0.3. In Rust, this is `std::net`. [`sockets`](permissions.md) must be declared |
| `wasi:tls@0.3.0-draft` | The app performs TLS on a socket. The program only sees plain text, and the system verifies the certificate. This is a draft of WASI and will be replaced by the final version when it is released |

All connections pass the [firewall](permissions.md#firewall). `wasi:sockets` only applies the rules of the plug-in. A daemon that connects on behalf of a task should use `http.fetch` with `task`.
