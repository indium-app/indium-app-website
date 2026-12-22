---
title: 登入
description: 讓使用者登入網站，下載時帶上登入，插件本身不用碰到 cookie。
---
# 登入

需要會員才能下載的網站，讓使用者在 Indium 的登入視窗裡登入。視窗裡是真的網站，你的程式看不到使用者打的密碼。

```json
"accounts": [
  { "id": "site", "title": "相簿會員", "start": "https://photos.example/login", "doneWhenCookie": "session" }
],
"settings": [
  { "name": "login", "title": "帳號", "type": "account", "account": "site" }
]
```

- `start`：登入頁。
- `doneWhenCookie`：出現這個 cookie 就算登入完成，視窗自己關掉。沒寫就由使用者按「完成」。
- `account` 欄位在設定頁顯示「登入」或「已登入」，也可以登出。

## 使用登入

權限寫 `"cookies": "managed"`：**下載和連線會帶上登入，但插件看不到 cookie 的內容。** 大部分插件這樣就夠了，審查也比較容易過。

```js
// 解析時帶上登入
const response = await fetch('https://photos.example/api/me', { credentials: 'jar' });

// 下載時帶上登入（真正開始下載時才讀，所以不會過期）
return { tasks: [{ name: '原圖.jpg', request: { url, cookies: 'jar' } }] };
```

## 還沒登入，或過期了

- 解析時：`return indium.needsLogin()`。登入視窗會打開，完成後自動再解析一次。
- 有好幾個帳號時，寫 id：`indium.needsLogin('site', '這本相簿只有會員能看')`。
- 引擎裡：`indium.state({ needsLogin: true })`。
- 內建的引擎下載時收到 401 或 403，會自動標成「需要登入」。

怎麼知道有沒有登入：

```js
if (!(await indium.jar.has('photos.example', 'session'))) return indium.needsLogin();
```

## 好幾個帳號

`indium.jar.save('工作')` 把現在整份登入狀態存成一個名字，`load('工作')` 換回來。插件只看得到名字。

## 真的需要 cookie 的內容

`"cookies": "read"` 會讓插件碰得到登入資料。目前只有轉換來的 Gopeed 擴充（`getCookies`）和使用者腳本（`GM_cookie`）用得到，
自己寫的插件用 `managed` 就好。安裝時會寫明，審查也比較嚴。
