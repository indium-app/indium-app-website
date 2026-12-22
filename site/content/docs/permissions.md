---
title: 權限
description: 每一個權限的意思、使用者看到什麼，以及怎麼寫才容易通過審查。
---
# 權限

每一區各寫各的 `permissions`。沒有寫的就不能做，用到時會丟錯誤。安裝前，使用者會看到全部的權限。

```json
"permissions": {
  "network": ["api.example.com", "*.cdn.example"],
  "cookies": "managed",
  "tasks": true,
  "storage": true
}
```

| 權限 | 值 | 可以做什麼 |
|---|---|---|
| `network` | 主機的清單 | 用 `fetch` 連到這些網站。`*.example.com` 包含 `example.com`；`*` 是全部。每次轉址都會再檢查 |
| `transfers` | `true` | 引擎可以用委託傳輸。**可以抓任何網址，不受 `network` 限制**，畫面上會照實寫 |
| `tasks` | `true` | 用 `indium.tasks` 建立和查看自己的任務。解析連結不需要 |
| `storage` | `true` | 用 `indium.storage` 記住東西 |
| `cookies` | `none`、`managed`、`read` | 用這個插件的登入，見[登入](login.md) |
| `sockets` | `tcp`、`udp`、`listen` | 只有 [Linux 程式](linux.md)用 |
| `web` | 物件 | 插件的瀏覽器，見下面 |

## `web`

| 欄位 | 說明 |
|---|---|
| `navigate` | 可以打開哪些網站，格式和 `network` 一樣 |
| `downloads` | `{ "page": "on", "user": "on" }`，見[網頁上的下載](browser.md#網頁上的下載) |
| `linkMenu` | 長按選單的項目 |
| `sniff` | 要找的媒體，見[找出影片和音訊](browser.md#找出影片和音訊) |
| `script` | `page`：你的程式和網頁自己的 JS 在同一個環境跑。預設是分開的 |

## 上架之後

審查過的權限會寫進簽過章的插件目錄，App 以那份為準：

- 插件包裡就算寫得比較多，也拿不到。
- 更新要更多權限時，會列出多了什麼，使用者同意才更新。

## 寫得剛好

- `network` 列出真的要連的主機，不要因為方便就寫 `*`。檔案本身放在哪個主機不用寫：檔案是 Indium 下載的。
- 引擎不用連網就不要給 `network`。
- 不需要登入就不要寫 `cookies`。
- 說明裡寫清楚為什麼需要每一項，審查會快很多。
