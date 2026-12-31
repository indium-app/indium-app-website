---
title: 打包和安裝
nav: 打包和安裝
description: 插件資料夾的內容、安裝到 App 測試的方式，以及打包成一個檔案的方式。
---
# 打包和安裝

插件以資料夾的形式存在，開發時可以直接安裝這個資料夾。提供給其他使用者時，通常打包成一個檔案，並經由插件目錄發佈。

以下是資料夾裡可能包含的檔案，只有 `plugin.json` 是必要的：

```
my-plugin/
  plugin.json          必要的宣告檔
  engine.js            engine.entry
  ui.js                operation.entry
  ui/index.html        pages[].entry
  count.js             scripts[].file
  icon.png             icon
  locales/en.json      翻譯
  plugin.wasm          WASM 的 entry
  overlay.zip          Linux 的 overlay
```

`plugin.json` 裡的路徑都以這個資料夾為起點。原始碼和開發工具的檔案也可以放在資料夾裡，上架時用 [`include`](publish.md#需要編譯的插件) 選擇要包含的檔案。

## 各種 runtime 需要的檔案

| runtime | 編譯 | 放進資料夾的檔案 |
|---|---|---|
| [JavaScript](js.md) | 不需要。使用 npm 套件時，必須先[打包成一個檔案](js.md#和-app-溝通) | `.js` |
| [WASM](wasm.md) | 使用 `cargo build` 或 `componentize-go` | 一個 `.wasm` |
| [Linux](linux.md) | 編譯成 `linux/arm64` | 包含程式的 `overlay.zip` |

## 安裝到 App 測試

開發期間可以從資料夾安裝插件，步驟見[第一個插件](start.md#安裝)。

需要頻繁修改時，可以在電腦上執行[開發用的插件目錄](https://github.com/HuJK/indium-download-manager/tree/main/Samples/dev-server)，之後在 App 裡按下更新就能取得新的版本。

- 每次修改都要把 `version` 加大。
- `id` 相同的插件會視為更新，並保留設定和資料。
- 插件的紀錄位於插件設定頁的最下方。

## 打包成一個檔案

```sh
market-tool pack ./my-plugin my-plugin.tar
```

內容相同的資料夾，打包的結果一定完全相同。上架時會自動執行這個步驟，不需要手動打包。`market-tool` 的安裝方式見[首次上架的準備](publish.md#首次上架的準備)。

## 上架之前的檢查

- 只宣告實際使用的權限。`network` 能列出具體的主機時，不要使用 `*`。
- 提供 `icon`、`summary` 和至少一種[翻譯](locales.md)。
- 守護進程必須[遵守任務的防火牆](daemon.md#任務的防火牆)。

完成之後，可以依照[上架說明](publish.md)發佈插件。
