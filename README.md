# indium-app-website

[indium-app.github.io](https://indium-app.github.io) 的原始碼，也是官方插件目錄的登錄 repo。

- **上架插件**：看 [CONTRIBUTING.md](CONTRIBUTING.md)。
- **回報插件的問題**：開 issue。

## 裡面有什麼

| | |
|---|---|
| `lists/se/plugins/`、`lists/extra/plugins/` | 兩份清單，每個插件一個檔案 |
| `market.json` | 清單的設定和公鑰 |
| `site/` | 網站：`content/` 是內容，`examples/` 是文件裡的範例插件，`build.py` 把它們變成網頁 |
| `scripts/`、`.github/`、`pages/`、`CONTRIBUTING.md`、`STORE.md` | 和別人架的插件目錄共用的部分，從 App 原始碼的 `market-template/` 複製來的，**要改請改那邊** |

合併到 `main` 之後，CI 會簽兩份清單、把插件包放進這個 repo 的 release，再把整個網站推到 `indium-app/indium-app.github.io`。

## 在自己的電腦看網站

只要 Python 3，不用裝套件：

```sh
python3 -I site/build.py out
python3 -m http.server -d out 8000
```

內部的連結或錨點壞掉時，編譯會失敗。插件目錄的兩頁要有簽過章的清單才看得到內容。

## 中文和英文

每一頁都有兩種語言，少一種就編譯失敗：

| | 內容 | 網址 |
|---|---|---|
| 中文 | `site/content/` | `/…` |
| 英文 | `site/content/en/` | `/en/…` |

- 兩邊的標題要一樣多、層級一樣、順序一樣。錨點用英文的，中文的也能用。
- 標題改名時，把舊的寫進 `site.json` 的 `renamed`，舊的連結才不會壞。
- 網站自己的文字（選單、架構圖、下載區）在兩邊的 `site.json`。
- `site/assets/language.js` 照瀏覽器的語言帶讀者到對的那一頁；在頁面上方選過的優先。
- 發新版時，兩邊的 `changelog.md` 都要寫。

## 寫手冊

用說明文的寫法：完整的句子，主詞是插件、程式、App、使用者，不用「你」。每頁先說明這是什麼、什麼時候用，再列出細節；表格只用來查欄位，每一列都有說明。

`site/content/site.json` 是手冊的目錄（`docs`）、第一頁的架構圖（`map`）、搬走的網址轉到哪裡（`moved`）。Markdown 之外多了幾種寫法，都自己佔一行：

| | |
|---|---|
| `{{map}}` | 架構圖。每一格和每條線都連到一節，`tip` 是滑鼠移過去時的一句話 |
| `{{summary}}` | 這一頁的函式和型別 |
| `{{call report.files}}`、`{{called engine.add}}` | 放在簽名下面：這個函式在 `indium.wit` 裡的名稱。前者是程式呼叫的，後者是 App 呼叫的 |
| `{{calls}}`、`{{called}}` | 上面標過的全部，排成表 |
| `{{file examples/…}}` | 範例的檔案 |

第二欄叫「型別」的表格會排成選項的列表。

文件裡的範例插件（`site/examples/`）由 App 的測試 `DocumentationExamplesTests` 和 `DocumentationHelloTests` 真的執行過，改了要一起跑。

## 管理員的設定

- `signing` 環境（只有 `main` 能用）有三個 secret：`MARKET_SIGNING_KEY_STORE`、`MARKET_SIGNING_KEY_FULL`、`SITE_DEPLOY_KEY`。
  最後一個是 `indium-app.github.io` 的 deploy key，要能寫入。
- `indium-app.github.io` 的 Pages 設成從 `main` 部署。
- 改了 `market-tool` 之後，更新 `market.json` 的 `tool.commit`。
