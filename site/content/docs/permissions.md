---
title: 權限和防火牆
nav: 權限和防火牆
description: 插件需要的權限，以及控制連線的防火牆規則。沒有宣告的功能不能使用。
---
# 權限和防火牆

權限決定插件的程式能使用哪些功能。插件必須在 `plugin.json` 裡宣告需要的權限，沒有宣告的功能一律不能使用。

```json
"engine": {
  "permissions": { "network": ["photos.example"], "storage": true }
}
```

`operation`、`engine` 和 `runtime` 各自宣告自己的權限。其中 `network`、`firewall`、`sockets` 由整個插件共用，App 會把各區段宣告的內容合併。

使用者在安裝之前會看到插件宣告的所有權限。更新後的版本需要更多權限時，要經過使用者同意才會更新。

## `permissions`

| 權限 | 型別 | 說明 |
|---|---|---|
| `network` | `string[]` | 可以連線的主機，適用於[網路](network.md)、[子任務](subtasks.md)和 [FFmpeg](media.md)。`*.example.com` 也包含 `example.com`，`*` 代表所有主機 |
| `sockets` | `string[]` | 可以使用的底層連線：`tcp`、`udp`，以及接受外部連線的 `listen`。[`indium.net`](network.md#netconnect)、[WASM](wasm.md#連線) 和 [Linux](linux.md#防火牆) 的 socket 都需要這項權限 |
| `firewall` | [`FirewallRules`](#防火牆) | 防火牆規則，用來指定埠、IP 範圍，或阻擋其中一部分連線 |
| `web` | [`WebPermissions`](#web) | 瀏覽器和網頁的權限 |
| `tasks` | `boolean` | 可以使用 [`indium.tasks`](tasks.md) |
| `engines` | `string[]` | 可以把任務交給哪些插件的 Task 處理，值是插件的 id |
| `storage` | `boolean` | 可以使用 [`indium.storage`](storage.md) |
| `cookies` | `'none' \| 'managed' \| 'read'` | [登入](storage.md#登入)的使用方式。`managed` 可以使用登入，但看不到內容；`read` 可以讀取內容。同時宣告 `managed` 和 `sockets` 的插件[也能讀取內容](storage.md#jarread) |

`network` 應該列出插件實際會連線的主機，包括 [`onAdd`](engine.md#engineonadd) 回傳的檔案和子任務下載的檔案所在的主機。UI 用 [`tasks.create`](tasks.md#taskscreate) 交給其他引擎下載的檔案不需要列出。

## `web`

`web` 是瀏覽器、網址頁面和背景網頁的權限。

| 欄位 | 型別 | 說明 |
|---|---|---|
| `navigate` | `string[]` | 可以打開的網站，`*` 代表所有網站 |
| `downloads` | `{ page?, user? }` | 下載的[處理方式](#downloads)。`page` 是網頁觸發的下載，`user` 是使用者長按連結後選擇的下載 |
| `linkMenu` | `(string \| object)[]` | 長按連結時的選單項目。`"download"` 是「下載連結」。自訂的項目寫成 `{ "id": "save", "title": "收藏" }`，使用者選擇時送出 [`menu`](browser.md#menu) 事件 |
| `sniff` | `string[]` | 要偵測的媒體：`hls`、`dash`、`video`、`audio`，或代表全部的 `all`。另外，`mse` 用於[錄製](browser.md#browserrecord)，`fullscreen` 用於[偵測進入全螢幕的影片](browser.md#browserdetect)，`all` 也包含這兩項 |
| `openApps` | `'off' \| 'on' \| 'event'` | 網頁[能否打開其他 App](#openapps) |
| `script` | `'page'` | 讓腳本和網頁自己的程式在同一個環境執行。省略時兩者的環境是分開的 |

### `downloads`

這個欄位決定網頁出現下載時，由 App 處理還是由插件的程式判斷。

| 值 | 說明 |
|---|---|
| `on` | 預設值。遇到附件或瀏覽器無法顯示的內容時，打開新增下載視窗。使用者取消時，由網頁繼續處理 |
| `event` | 每個回應都送出 [`download`](browser.md#download) 事件，由程式判斷 |
| `off` | 不下載 |

### `openApps`

這個欄位決定網頁上的連結能否離開瀏覽器，跳到其他 App。

| 值 | 說明 |
|---|---|
| `off` | 預設值。連結留在網頁裡打開，其他 App 專用的網址（例如 `youtube:`、`mailto:`）沒有作用 |
| `on` | 有 App 能處理這個連結時，跳到那個 App，行為和 Safari 相同 |
| `event` | 送出 [`openApp`](browser.md#openapp) 事件，由程式判斷 |

## 防火牆

防火牆規則的型別是 `FirewallRules`，用來精確控制插件的連線。`network` 和 `sockets` 是它的簡寫。同時宣告時，優先採用 `firewall` 的規則。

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

`names` 是依照網域判斷的規則：

| `names` | 型別 | 說明 |
|---|---|---|
| `hosts` | `string[]` | 規則適用的網域 |
| `action` | `'allow' \| 'drop'` | 放行或阻擋 |

`packets` 是依照位址和埠判斷的規則：

| `packets` | 型別 | 預設 | 說明 |
|---|---|---|---|
| `direction` | `'outbound' \| 'inbound'` | `outbound` | 連線的方向 |
| `transport` | `'tcp' \| 'udp' \| 'any'` | `any` | 傳輸協定 |
| `endpoints` | `string[]` | | 位址和埠，例如 `192.168.0.0/16`、`0.0.0.0/0:5353`、`[::/0]:5353`、`*:6881-6889`、`*` |
| `action` | `'allow' \| 'drop'` | | 放行或阻擋 |

App 依照以下的順序判斷一條連線：

1. `names` 和 `packets` 各自由上往下比對，以第一條符合的規則為準。
2. 其中一邊的結果是 `drop` 時，阻擋連線。
3. 其中一邊的結果是 `allow` 時，放行連線。
4. 兩邊都沒有符合的規則時，阻擋連線。任務的防火牆在這種情況下採用它的 `default`。

使用代理時，比對的對象是代理的位址和目標的網域。

### 三層規則

App、插件和任務各有一份規則，三層都放行時才能連線。使用者可以修改每一層的規則。

任務的規則由 App 執行。守護進程是例外，必須由[程式自己遵守](daemon.md#任務的防火牆)。
