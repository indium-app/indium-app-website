---
title: WASM
nav: WASM
description: 以 WASI 0.3 的 component 撰寫程式，可以使用 Rust、Go 或其他語言。
---
# WASM

WASM 適合需要大量計算的插件，或已經有 Rust、Go 程式庫可以使用的情況。程式編譯成 WebAssembly 的 component，匯出由 App 呼叫的函式，並匯入 App 提供的函式。

| 項目 | 內容 |
|---|---|
| 可以撰寫的程式 | [Task](engine.md)、[守護進程](daemon.md) |
| 宣告 | `env: "wasm"` 和 `entry` |
| 格式 | WASI 0.3 的 component，其中也可以使用 0.2 的介面 |
| 記憶體上限 | 1 GB |
| 紀錄 | stdout、stderr 和 `log.write` |

在 iOS 上，WASM 以直譯的方式執行，速度比電腦慢很多。WASM 的程式不能使用執行緒。

## 和 App 溝通

1. 把 [`indium.wit`](https://github.com/HuJK/indium-download-manager/blob/main/Wasm/wit/indium.wit) 複製到專案的 `wit/` 資料夾，用它產生型別。
2. 選擇一個 world。Task 使用 `task-program`，守護進程使用 `daemon-program`。
3. 實作 world 要求的[每一個函式](runtime.md#app-呼叫的函式)，App 會呼叫這些函式。不需要的函式保留空的內容。
4. 使用[匯入的函式](runtime.md#程式呼叫的函式)執行工作。
5. 編譯程式，把 `.wasm` 檔放進插件的資料夾，並在 `entry` 填寫檔名。

## 範例

以下的插件和[第一個插件](start.md)的功能相同，以 Rust 撰寫：

{{file examples/hello-wasm/plugin.json}}

{{file examples/hello-wasm/Cargo.toml}}

{{file examples/hello-wasm/src/lib.rs}}

編譯的指令如下：

```sh
rustup target add wasm32-wasip3
cargo build --release --target wasm32-wasip3
cp target/wasm32-wasip3/release/hello.wasm .
```

App 原始碼的 `Samples/indium-plugin-unpack` 是比較完整的例子。上架的插件必須能讓其他人編譯出完全相同的檔案，見[需要編譯的插件](publish.md#需要編譯的插件)。

## Go

Go 使用 [`componentize-go`](https://github.com/bytecodealliance/componentize-go) 編譯，需要 Go 1.27.1 以上的版本：

```sh
componentize-go -d wit -w task-program bindings
componentize-go -d wit -w task-program build -o plugin.wasm
```

App 呼叫的函式寫在 `export_indium_plugin_engine` 套件，守護進程另外需要 `export_indium_plugin_daemon`。目前 Go 還沒有收錄所需的修改，因此 `componentize-go` 第一次執行時，會下載一份修改過的 Go。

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

// Update、Child、Page、Priority、Stop、Settings：不需要的函式保留空的內容
```

使用 Go 時有以下的限制：

- 所有的 goroutine 都停下，而且沒有在等待 App 時，App 呼叫的函式就會結束。因此不能在 `Start` 裡等待另一個事件，而是要在處理該事件的函式裡繼續執行。
- `time.Sleep` 會造成同樣的情況，使任務失敗。應該改用 `wasi:clocks/monotonic-clock@0.3.0` 的 `WaitFor`。
- `net` 套件不能連線。應該改用 `http.Fetch` 或 `wasi:sockets@0.3.0`。
- App 回傳的資料會持續佔用記憶體，這是 `componentize-go` 目前的問題。大量使用 `http.Fetch`、`file.Read` 或 `crypto` 時，可以用 `go.bytecodealliance.org/pkg/wit/runtime` 的 `Unpin()` 釋放。其他 goroutine 正在等待 App 回應時，不能呼叫 `Unpin()`。

## 執行

- 程式的函式只有在 `await` 時才會切換。長時間計算時，必須定期讓出執行權，否則無法收到 `stop`。Rust 使用 `wit_bindgen::yield_async().await`，Go 使用 `async.Yield()`。
- App 呼叫 `stop` 之後，如果程式在 5 秒內沒有結束，會被強制結束。
- 程式當掉或 `panic` 時，任務失敗，原因會寫入紀錄。

## 檔案

程式以一般的檔案函式存取以下的資料夾：

| 路徑 | 內容 |
|---|---|
| `/task` | Task 的任務資料夾。執行 `add` 時還不存在 |
| `/data` | 守護進程自己的資料夾，內容會一直保留 |
| `/tasks/<任務 id>` | 守護進程的任務資料夾，任務執行時才存在 |
| `/mnt/<handle 的 id>` | 掛載的 [handle](types.md#handle) |

`begin.folder` 是任務資料夾的位置。

`files.mount(id)` 掛載使用者選擇的檔案或資料夾，並回傳路徑。之後可以用 `std::fs` 或 `os` 讀寫。掛載檔案時，路徑是 `/mnt/<id>/<檔名>`。`files.unmount(id)` 可以提早卸載。

```rust
let folder = prompt::folder(Some(task), false, false, question).await?.unwrap();
let at = files::mount(folder.id).await?;
for entry in std::fs::read_dir(&at)? { … }
```

使用磁碟[不支援的名稱](files.md#檔名)時，會得到錯誤 `invalid`。可以先用 `files.info` 查詢磁碟的特性。不能建立連結，嘗試時會得到錯誤 `not-permitted`。

## 加密

```wit
digest: func(hash: string, data: list<u8>) -> result<list<u8>, error>;
hmac: func(hash: string, key: list<u8>, data: list<u8>) -> result<list<u8>, error>;
encrypt: func(cipher: cipher, data: list<u8>) -> result<list<u8>, error>;
decrypt: func(cipher: cipher, data: list<u8>) -> result<list<u8>, error>;
```

[介面](runtime.md)的 `crypto` 由 App 使用 CPU 的專用指令計算。程式自己附帶的加密程式庫以直譯的方式執行，速度會慢幾百倍，因此應該優先使用這組函式。

| `cipher` 的欄位 | 說明 |
|---|---|
| `name` | 演算法：`AES-CBC`（使用 PKCS #7 填補）、`AES-CTR` 或 `AES-GCM`（最後 16 個位元組是 tag） |
| `key` | 金鑰，長度是 16、24 或 32 個位元組 |
| `iv` | 初始向量，長度是 16 個位元組，`AES-GCM` 至少需要 12 個位元組。使用 `AES-CTR` 時，是計數器的初始值 |
| `counter-length` | `AES-CTR` 的計數器使用的位元數，預設是 128 |
| `additional-data` | `AES-GCM` 一併驗證的資料 |

`hash` 可以是 `SHA-1`、`SHA-256`、`SHA-384` 或 `SHA-512`。解密失敗時，錯誤的名稱是 `OperationError`。

```rust
use indium::plugin::crypto::{Cipher, decrypt};

let cipher = Cipher { name: "AES-CBC".into(), key, iv, counter_length: None, additional_data: None };
let plain = decrypt(&cipher, &data)?;
```

## 連線

| 介面 | 說明 |
|---|---|
| `http.fetch` | 和 JavaScript 的 [`fetch`](network.md) 相同，支援登入、代理和指紋 |
| `wasi:http` | 標準的 HTTP 用戶端，支援 0.2 和 0.3 |
| `wasi:sockets` | 底層連線，支援 0.2 和 0.3，在 Rust 裡對應到 `std::net`。需要宣告 [`sockets`](permissions.md) |
| `wasi:tls@0.3.0-draft` | 由 App 在 socket 上執行 TLS。程式只會看到明文，憑證由系統驗證。這是 WASI 的草案，正式版發佈後會改用正式版 |

所有連線都經過[防火牆](permissions.md#防火牆)。`wasi:sockets` 只套用插件的規則。守護進程替任務連線時，應該使用 `http.fetch`，並提供 `task`。
