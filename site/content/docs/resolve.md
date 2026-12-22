---
title: 解析連結
description: 用 onResolve 把使用者貼的連結變成檔案，以及錯誤訊息、登入、指定引擎。
---
# 解析連結

使用者貼上連結，插件回答裡面有哪些檔案。需要操作區有程式（`entry`），以及 [`accepts`](manifest.md#accepts認得哪些輸入)。

```js
indium.operation.onResolve(async (input, options) => {
  return { name: '相簿名稱', tasks: [ /* 檔案 */ ] };
});
```

- `input`：使用者貼的那一行。
- `options`：`newTask` 欄位的值。使用者沒有指定這個插件時是空的，所以要自己有預設值。
- 每解析一行就開一個新的執行環境，用完就關，不要靠全域變數記東西。要記就用 [`indium.storage`](api.md#儲存)。
- 最久 60 秒。

## 檔案

`tasks` 裡每一個可以只寫網址，也可以寫清楚：

```js
{
  name: '第一集.mp4',            // 沒寫就由網址或伺服器決定
  path: '第一季',                // 子資料夾
  size: 73400320,               // 知道的話，預覽時會顯示
  request: {
    url: 'https://cdn.example/1.mp4',
    method: 'GET',
    headers: { Referer: input },
    body: null,
    cookies: 'jar',             // 帶上這個插件的登入，見「登入」
  },
  engine: 'auto',
  options: {},                  // 給引擎的選項
}
```

一個檔案就是檔案任務，好幾個檔案是資料夾任務，資料夾叫 `name`。相對的網址會接在 `input` 後面。

## 用哪個引擎下載

`engine` 平常不用寫，Indium 會選能在背景下載的。要指定時：

| 值 | 引擎 |
|---|---|
| `auto` 或不寫 | 由 Indium 選 |
| `builtin/http` | 一般的檔案，在背景也會下載 |
| `builtin/hls` | HLS（`.m3u8`）和 DASH（`.mpd`），存成 MP4 |
| `self` | [自己的引擎](engine.md) |

## 沒辦法解析的時候

| 情況 | 怎麼做 | 結果 |
|---|---|---|
| 這個連結不是給我的 | 回傳 `null` | 問下一個插件；都沒有就直接下載這個網址 |
| 要告訴使用者原因 | `throw new MessageError('這部影片已經刪除')` | 原文顯示給使用者，不再問別的插件 |
| 需要登入 | `return indium.needsLogin()` | 打開登入視窗，登入後自動再解析一次 |
| 設定沒填好 | `return indium.needsSettings('先填 API 金鑰')` | 打開插件的設定頁 |
| 其他錯誤 | 照常丟出 | 問下一個插件；都失敗就顯示「無法解析」和你的錯誤 |

給使用者看的話請用 `MessageError`，並寫成使用者看得懂的句子。
