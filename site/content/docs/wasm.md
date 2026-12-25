---
title: WASM
nav: WASM
description: WebAssembly 寫的 Task 和守護進程：編譯、檔案、連線。
---
# WASM

| | |
|---|---|
| 可用 | Task、[守護進程](daemon.md) |
| 宣告 | `env: "wasm"`、`entry` |
| 格式 | WASI 0.3 的 component，底下也可以用 0.2。Rust：`wasm32-wasip3`；[Go](#go)：`componentize-go` |
| 函式 | [介面](interface.md) |
| 記憶體 | 1 GB |
| 紀錄 | stdout、stderr、`log.write` |

```json
"engine": {
  "env": "wasm",
  "entry": "unpack.wasm",
  "permissions": { "network": ["files.example.com"] }
}
```

iOS 上是直譯執行，比電腦慢很多。沒有執行緒。

完整的例子是 `Samples/indium-plugin-unpack`。

## 編譯

1. 把 [`indium.wit`](https://github.com/HuJK/indium-download-manager/blob/main/Wasm/wit/indium.wit) 複製到 `wit/`。
2. 選一個 world：Task 是 `task-program`，守護進程是 `daemon-program`。
3. 編譯，把 `.wasm` 放進插件的資料夾。

```toml
[lib]
crate-type = ["cdylib"]

[dependencies]
wit-bindgen = { version = "0.64", features = ["async"] }
```

```rust
wit_bindgen::generate!({ world: "task-program", path: "wit", generate_all });

use exports::indium::plugin::engine::*;
use indium::plugin::report;

struct Plugin;

impl Guest for Plugin {
    async fn add(_: Offer, _: Vec<(String, Any)>) -> Result<Answer, Error> {
        Ok(Answer::AsIs)
    }
    async fn start(begin: Begin) -> Result<(), Error> {
        std::fs::write(format!("{}/hello.txt", begin.folder), "hello").unwrap();
        report::state(&begin.task, &report::TaskStatus::Completed);
        Ok(())
    }
    // update、child、page、priority、stop、settings：不需要的留空
}

export!(Plugin);
```

```sh
rustup target add wasm32-wasip3
cargo build --release --target wasm32-wasip3
```

world 裡的函式都要有。上架時別人要能編出一模一樣的檔案，見[要編譯的插件](publish.md#要編譯的插件)。

### Go

用 [`componentize-go`](https://github.com/bytecodealliance/componentize-go)，要 Go 1.27.1 以上：

```sh
componentize-go -d wit -w task-program bindings
componentize-go -d wit -w task-program build -o plugin.wasm
```

函式寫在 `export_indium_plugin_engine`，守護進程還有 `export_indium_plugin_daemon`。需要的改動 Go 還沒收，所以第一次會下載一份改過的 Go。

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

// Update、Child、Page、Priority、Stop、Settings：不需要的留空
```

- App 呼叫的函式，在全部的 goroutine 都停下、又沒有在等 App 時就結束。所以不能在 `Start` 裡等另一個事件，等事件來了，在那個函式裡接著做。
- `time.Sleep` 也是這樣，會讓任務失敗。用 `wasi:clocks/monotonic-clock@0.3.0` 的 `WaitFor`。
- `net` 不能連線。用 `http.Fetch` 或 `wasi:sockets@0.3.0`。
- App 回傳的資料會一直佔著記憶體，這是 `componentize-go` 目前的問題。大量使用 `http.Fetch`、`file.Read` 或 `crypto` 時，用 `go.bytecodealliance.org/pkg/wit/runtime` 的 `Unpin()` 放掉。別的 goroutine 正在等 App 回答時不能呼叫。

## 執行

- 函式之間只在 `await` 時輪流。長時間計算要偶爾讓一下，不然聽不到 `stop`：Rust 是 `wit_bindgen::yield_async().await`，Go 是 `async.Yield()`。
- `stop` 之後 5 秒還沒結束的，會被強制結束。
- 當掉或 `panic` 時任務失敗，原因在紀錄裡。

## 檔案

| 路徑 | |
|---|---|
| `/task` | Task 的任務資料夾。`add` 時沒有 |
| `/data` | 守護進程自己的資料夾，會留著 |
| `/tasks/<任務 id>` | 守護進程的任務資料夾，任務在跑時才有 |
| `/mnt/<handle 的 id>` | 掛載的 [handle](handle.md) |

`begin.folder` 就是任務資料夾的位置。

`files.mount(id)` 掛載使用者選的檔案或資料夾，回傳路徑，之後用 `std::fs` 或 `os` 讀寫。檔案是 `/mnt/<id>/<檔名>`。`files.unmount(id)` 提早拿掉。

```rust
let folder = prompt::folder(Some(task), false, false, question).await?.unwrap();
let at = files::mount(folder.id).await?;
for entry in std::fs::read_dir(&at)? { … }
```

磁碟[放不下的名稱](fs.md#檔名)得到 `invalid`，可以先用 `files.info` 查。不能建立連結，得到 `not-permitted`。

## 加密

```wit
digest: func(hash: string, data: list<u8>) -> result<list<u8>, error>;
hmac: func(hash: string, key: list<u8>, data: list<u8>) -> result<list<u8>, error>;
encrypt: func(cipher: cipher, data: list<u8>) -> result<list<u8>, error>;
decrypt: func(cipher: cipher, data: list<u8>) -> result<list<u8>, error>;
```

[介面](interface.md)的 `crypto`，由 App 用 CPU 的指令算。自己帶的實作是直譯執行，慢幾百倍。

| `cipher` | |
|---|---|
| `name` | `AES-CBC`（PKCS #7 補齊）、`AES-CTR`、`AES-GCM`（最後 16 bytes 是 tag） |
| `key` | 16、24 或 32 bytes |
| `iv` | 16 bytes，`AES-GCM` 至少 12 bytes。`AES-CTR` 是第一個計數器 |
| `counter-length` | `AES-CTR` 的計數器有幾個 bit，預設 128 |
| `additional-data` | `AES-GCM` 一起驗證的資料 |

`hash` 是 `SHA-1`、`SHA-256`、`SHA-384` 或 `SHA-512`。解不開時的錯誤是 `OperationError`。

```rust
use indium::plugin::crypto::{Cipher, decrypt};

let cipher = Cipher { name: "AES-CBC".into(), key, iv, counter_length: None, additional_data: None };
let plain = decrypt(&cipher, &data)?;
```

## 連線

| | |
|---|---|
| `http.fetch` | 和 JS 的 [`fetch`](fetch.md) 一樣，有登入、代理和指紋 |
| `wasi:http` | 標準的 HTTP client，0.2 和 0.3 |
| `wasi:sockets` | 底層連線，0.2 和 0.3，Rust 是 `std::net`。要宣告 [`sockets`](permissions.md) |
| `wasi:tls@0.3.0-draft` | 在 socket 上由 App 做 TLS，程式只看到明文，憑證由系統判斷。這是 WASI 的草案，正式版出來會跟著換 |

全部都要經過[防火牆](permissions.md#防火牆)。`wasi:sockets` 只照插件的規則；守護進程替任務連線時用 `http.fetch`，給它 `task`。
