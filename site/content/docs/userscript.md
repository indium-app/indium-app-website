---
title: 使用者腳本
nav: `.user.js`
description: 支援的標頭和 GM 函式。
---
# `.user.js`

和 Tampermonkey 的腳本相容，直接安裝成[附加腳本](scripts.md#附加腳本)。

## 標頭

| 標頭 | |
|---|---|
| `@match`、`@include`、`@exclude`、`@exclude-match` | 哪些網頁 |
| `@run-at`、`@noframes`、`@inject-into`、`@sandbox`、`@unwrap` | 怎麼跑 |
| `@connect` | 能連哪些主機 |
| `@require`、`@resource` | 其他檔案 |
| `@icon`、`@name:ja` 這類標了語言的 | |

沒有 `@run-in`。

## 函式

`GM_*` 和 `GM.*` 兩種寫法都有，`log` 只有 `GM_log`。`addValueChangeListener`、`removeValueChangeListener` 的 `@grant` 要寫 `GM_` 的名稱。

| 種類 | 函式 |
|---|---|
| 資料 | `getValue`、`setValue`、`deleteValue`、`listValues`、`getValues`、`setValues`、`deleteValues`、`addValueChangeListener`、`removeValueChangeListener` |
| 連線 | `xmlhttpRequest`、`download`、`cookie` |
| 網頁 | `addStyle`、`addElement`、`getResourceText`、`getResourceURL`、`unsafeWindow` |
| 介面 | `registerMenuCommand`、`unregisterMenuCommand`、`notification`、`setClipboard`、`openInTab`、`audio` |
| 分頁 | `getTab`、`saveTab`、`getTabs`、`window.close`、`window.focus`、`window.onurlchange` |
| 其他 | `info`、`log` |

`GM_info.scriptHandler` 是 `Indium`。沒有 `GM_webRequest`。用到沒有的功能時，插件設定頁會寫出來。
