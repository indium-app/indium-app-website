---
title: 權限和防火牆
nav: 權限和防火牆
description: 能做什麼。沒寫的就不能做。
---
# 權限和防火牆

```json
"engine": {
  "permissions": { "network": ["photos.example"], "storage": true }
}
```

每一區各寫各的。`network`、`firewall`、`sockets` 是整個插件共用，各區寫的合在一起。

使用者安裝前會看到全部。更新要更多權限時，使用者同意才會更新。

## `permissions`

| 權限 | 型別 | |
|---|---|---|
| `network` | `string[]` | 能連的主機：[連線](network.md)、[子任務](subtasks.md)、[FFmpeg](media.md)。`*.example.com` 包含 `example.com`，`*` 是全部 |
| `sockets` | `string[]` | 底層連線：`tcp`、`udp`，讓別人連進來是 `listen`。[`indium.net`](network.md#netconnect)、[WASM](wasm.md#連線)、[Linux](linux.md#防火牆) 都要 |
| `firewall` | [`FirewallRules`](#防火牆) | 要指定埠、IP 範圍，或擋掉一部分時 |
| `web` | [`WebPermissions`](#web) | 瀏覽器和網頁 |
| `tasks` | `boolean` | [`indium.tasks`](tasks.md) |
| `engines` | `string[]` | 能把任務交給哪些插件的 Task，寫插件的 id |
| `storage` | `boolean` | [`indium.storage`](storage.md) |
| `cookies` | `'none' \| 'managed' \| 'read'` | [登入](storage.md#登入)。`managed` 用得到但看不到內容；`read` 看得到。`managed` 加上 `sockets` [也看得到](storage.md#jarread) |

`network` 列真的要連的主機，包括 [`onAdd`](engine.md#engineonadd) 回傳的、子任務抓的檔案。UI 用 [`tasks.create`](tasks.md#taskscreate) 交給其他引擎下載的不用寫。

## `web`

| 欄位 | 型別 | |
|---|---|---|
| `navigate` | `string[]` | 能打開的網站，`*` 是全部 |
| `downloads` | `{ page?, user? }` | 網頁自己觸發的、使用者長按選的下載[怎麼處理](#downloads) |
| `linkMenu` | `(string \| object)[]` | 長按連結的選單：`"download"` 是「下載連結」；自己的寫 `{ "id": "save", "title": "收藏" }`，按了送 [`menu`](browser.md#menu) 事件 |
| `sniff` | `string[]` | 要找的媒體：`hls`、`dash`、`video`、`audio`，或 `all`。`mse` 是[錄製](browser.md#browserrecord)，`fullscreen` 是[進全螢幕的影片](browser.md#browserdetect)，`all` 也包括這兩個 |
| `openApps` | `'off' \| 'on' \| 'event'` | 網頁[能不能打開其他 App](#openapps) |
| `script` | `'page'` | 腳本和網頁自己的程式在同一個環境。不寫是分開的 |

### `downloads`

| 值 | |
|---|---|
| `on` | 預設。附件和瀏覽器顯示不了的，打開新增下載視窗；取消就交回網頁 |
| `event` | 每個回應都送 [`download`](browser.md#download) 事件，由程式判斷 |
| `off` | 不下載 |

### `openApps`

| 值 | |
|---|---|
| `off` | 預設。連結留在網頁裡開，App 自己的網址（`youtube:`、`mailto:`）沒有作用 |
| `on` | 有 App 認得就跳過去，和 Safari 一樣 |
| `event` | 送 [`openApp`](browser.md#openapp) 事件，由程式判斷 |

## 防火牆

`FirewallRules`。`network` 和 `sockets` 是它的簡寫，一起寫時先看 `firewall`。

```json
"firewall": {
  "names": [
    { "hosts": ["ads.example.com"], "action": "drop" },
    { "hosts": ["*.example.com"], "action": "allow" }
  ],
  "packets": [
    { "transport": "udp", "endpoints": ["0.0.0.0/0:6881-6889", "[::/0]:6881-6889"], "action": "allow" }
  ]
}
```

| `names` | 型別 | |
|---|---|---|
| `hosts` | `string[]` | 網域 |
| `action` | `'allow' \| 'drop'` | |

| `packets` | 型別 | 預設 | |
|---|---|---|---|
| `direction` | `'outbound' \| 'inbound'` | `outbound` | |
| `transport` | `'tcp' \| 'udp' \| 'any'` | `any` | |
| `endpoints` | `string[]` | | `192.168.0.0/16`、`0.0.0.0/0:5353`、`[::/0]:5353`、`*:6881-6889`、`*` |
| `action` | `'allow' \| 'drop'` | | |

判斷的順序：

1. `names` 和 `packets` 各自由上往下，第一條符合的算數。
2. 任一邊說 `drop` 就擋。
3. 有一邊說 `allow` 就放行。
4. 都沒說就擋。任務的防火牆看它的 `default`。

用代理時，看的是代理的位址和目標的網域。

### 三層

App、插件、任務各有一份規則，每一層都放行才連得出去。使用者三層都能改。

任務那一層由 App 執行。只有守護進程要[自己遵守](daemon.md#任務的防火牆)。
