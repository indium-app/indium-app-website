---
title: WASM
description: 用 Go、Rust 或 C 寫引擎，編成 WebAssembly（WASI preview 1），和 Indium 用 JSON 訊息溝通。
---
# WASM

引擎可以是一個 WebAssembly 模組。適合計算多的工作，例如解壓縮，或想用現成的 Go、Rust 程式庫。

```json
"engine": {
  "env": "wasm",
  "entry": "unpack.wasm",
  "permissions": { "transfers": true }
}
```

- 模組要是 **WASI preview 1**：Go 用 `GOOS=wasip1 GOARCH=wasm`，Rust 用 `wasm32-wasip1`。
- 每個任務跑一份。任務資料夾掛在 `/task`，只看得到它，用一般的檔案函式讀寫。
- 沒有網路。要抓檔案用委託傳輸，和 [JS 引擎](engine.md#引擎怎麼活)一樣。
- 記憶體最多 256 MB。iOS 上是直譯執行，比電腦上慢很多。
- 印到 stdout、stderr 的東西進插件的紀錄。

## 四個函式

模組從 `indium` 匯入這四個函式，訊息都是 UTF-8 的 JSON。`buf`、`cap` 是你準備的緩衝區和它的大小，回傳值是訊息的長度：

| 函式 | 做什麼 |
|---|---|
| `next(buf, cap)` | 等下一則訊息 |
| `poll(buf, cap)` | 一樣，但沒有訊息時馬上回 0 |
| `call(req, reqLen, buf, cap)` | 送一個要求，答案寫進 `buf`。失敗時答案是 `{"error": "…"}` |
| `result(buf, cap)` | 上一則放不下時（長度大於 `cap`），換大一點的緩衝區再拿一次 |

參數和回傳值都是 32 位元整數。

## 訊息

收到的 `type` 有 `start`、`update`、`stop`、`transfer`，內容和 [JS 引擎的事件](engine.md#事件)一樣。
`transfer` 的種類寫在 `event`：`progress`、`finished`、`failed`。

送出去的要求：

```json
{ "op": "transfer", "request": { "url": "https://…" }, "file": "archive.zip" }
{ "op": "progress", "received": 1200, "expected": 5000, "phase": "解壓縮" }
{ "op": "files", "files": [ { "path": "a.txt", "size": 10, "received": 10 } ] }
{ "op": "save", "value": { "step": 3 } }
{ "op": "state", "state": "completed" }
{ "op": "state", "failed": "壓縮檔壞了" }
{ "op": "log", "message": "…" }
```

`transfer` 的答案是 `{ "id": "…" }`。

## 用 Go 寫

`Samples/indium-plugin-unpack` 的 `indium.go` 已經把這四個函式包好，複製過去就能用：

```go
func main() {
	for {
		m := Next()
		switch m.Type {
		case "start":
			// 下載：Transfer(m.Descriptor.Requests[0], "input")，然後等 transfer 訊息
			// 處理：讀 /task/input，寫 /task/output
			// 結束：Files(...)、Completed()
		case "stop":
			return
		}
	}
}
```

等傳輸時就待在 `Next()`。App 進背景時模組可能被結束，下次的 `start` 會列出已經抓好的檔案，和 JS 引擎一樣。

上架時要讓別人編得出一模一樣的檔案，見[上架](publish.md#要編譯的插件)。
