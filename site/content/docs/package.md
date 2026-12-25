---
title: 打包和安裝
nav: 打包和安裝
description: 資料夾裡放什麼，怎麼裝到 App，怎麼做成一個檔案。
---
# 打包和安裝

插件包就是插件的資料夾。

```
my-plugin/
  plugin.json          一定要有
  engine.js            engine.entry
  ui.js                operation.entry
  ui/index.html        pages[].entry
  count.js             scripts[].file
  icon.png             icon
  locales/en.json      翻譯
  plugin.wasm          WASM 的 entry
  overlay.zip          Linux 的 overlay
```

`plugin.json` 裡的路徑都從這個資料夾算起。原始碼和工具的檔案放在裡面也可以，上架時用 [`include`](publish.md#要編譯的插件) 只留要用的。

## 每種 runtime 要放什麼

| | 要先編譯 | 放進去的 |
|---|---|---|
| [JavaScript](js.md) | 不用。用到 npm 套件時[打包成一個檔案](js.md#接上-app) | `.js` |
| [WASM](wasm.md) | `cargo build` 或 `componentize-go` | 一個 `.wasm` |
| [Linux](linux.md) | 編成 `linux/arm64` | 裝著程式的 `overlay.zip` |

## 裝到 App 測試

用資料夾安裝，步驟在[第一個插件](start.md#安裝)。

要常常改時，在電腦上開[開發用的插件目錄](https://github.com/HuJK/indium-download-manager/tree/main/Samples/dev-server)，在 App 裡按更新。

- 每次改都把 `version` 加大。
- `id` 相同就是更新，設定和資料會留著。
- 紀錄在插件設定頁最下面。

## 做成一個檔案

```sh
market-tool pack ./my-plugin my-plugin.tar
```

一樣的檔案，做出來的一定一模一樣。上架不用自己做這一步。[安裝 `market-tool`](publish.md#第一次準備)。

## 上架前

- 權限只留用到的，`network` 列得出主機就不要寫 `*`。
- 有 `icon`、`summary`，和至少一種[翻譯](locales.md)。
- 守護進程[遵守任務的防火牆](daemon.md#任務的防火牆)。

然後[一個指令上架](publish.md)。
