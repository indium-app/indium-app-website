---
title: 自己的引擎
description: 檔案要分段抓、解密、合併或解壓縮時，寫一個自己的下載引擎。
---
# 自己的引擎

大部分插件不需要引擎：[解析連結](resolve.md)回傳網址，Indium 自己會下載。
檔案要分段抓、抓完要解密、合併或解壓縮，才需要自己的引擎。

{{file examples/parts/plugin.json}}

{{file examples/parts/operation.js}}

{{file examples/parts/engine.js}}

## 引擎怎麼活

每個任務有自己的一份引擎，任務開始時啟動，結束時消失。**引擎隨時可能被結束，之後再重新啟動**，例如 App 進背景的時候。

所以不要自己用 `fetch` 抓大檔案，用**委託傳輸** `indium.transfer()`：請 Indium 把一個網址抓成任務資料夾裡的一個檔案。
App 在背景時，傳輸會繼續，引擎先結束；傳輸完成後引擎重新啟動，`onStart` 的 `transfers` 告訴你哪些已經抓好。

上面的範例就是照這個寫的：`onStart` 先看哪些段已經有了，只抓缺的。

## 事件

| 事件 | 參數 |
|---|---|
| `onStart` | `descriptor`（要下載什麼）、`files`、`transfers`、`saved`、`options` |
| `onTransfer` | `type` 是 `progress`、`finished` 或 `failed`；`id`、`file`，加上 `received`、`expected` 或 `message` |
| `onUpdate` | 使用者改了選項（`options`），或任務的內容換了（`descriptor`） |
| `onStop` | `reason`：`pause`、`background` 或 `cancel`。有 5 秒可以收尾 |

`onStart` 的內容：

- `descriptor.requests`：請求的清單；`descriptor.name`：建議的名稱；`descriptor.options`：解析時給的 `options` 加上使用者改的。
- `files`：每個檔案該放在哪裡（`name`、`path`）。使用者可能改過檔名，**以這裡為準**。
- `transfers`：這個任務所有的委託傳輸：`id`、`file`、`phase`（`running`、`finished`、`failed`、`cancelled`）、`receivedBytes`、`expectedBytes`、`error`。
- `saved`：上次用 `indium.save()` 存的東西。

## 回報

```js
indium.progress({ received: 1200, expected: 5000, phase: '合併' });
indium.files([{ path: 'big.iso', size: 5000, received: 5000 }]);
indium.save({ step: 3 });        // 下次 onStart 的 saved
indium.state('completed');
```

| 狀態 | 意思 |
|---|---|
| `'completed'` | 完成。先用 `indium.files` 說有哪些檔案 |
| `{ failed: '原因' }` | 失敗，原因會顯示給使用者 |
| `{ needsUser: '要做什麼' }` | 停下來等使用者 |
| `{ needsLogin: true }` | 登入過期。使用者登入後會自動再開始 |

## 檔案

引擎只能讀寫自己任務的資料夾，用 [`indium.fs`](api.md#檔案)。一次最多讀 16 MB，記憶體總共 64 MB，所以大檔案要分段搬。

需要很多計算的（解壓縮、影音處理），用 [WASM](wasm.md) 會快很多。
