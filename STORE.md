# 架設插件目錄

插件目錄是 App 取得插件的來源。複製這個範本的儲存庫，就能建立自己的插件目錄，包括接收 PR、產生審查報告、簽章、發佈，以及供使用者瀏覽的網頁。官方的插件目錄也使用相同的程式和格式。

- **上架插件**的說明在 [CONTRIBUTING.md](CONTRIBUTING.md)。
- **架設插件目錄**的說明在本頁。
- 清單的格式、信任模型和 App 執行的檢查，記錄在 Indium 原始碼的 `docs/market.md`。

## 運作方式

1. 作者用 `market-tool publish` 提出 PR。PR 只加入一個檔案 `lists/<清單>/plugins/<id>.json`，內容是儲存庫的位置、已經簽章的 commit 和作者的公鑰。
2. `review` 工作依照相同的步驟製作插件包、驗證作者的簽章，並把報告留言在 PR 上。
3. 維護者審查並合併 PR。
4. `publish` 工作把新的插件包放進這個儲存庫的 release，更新 `<清單>.json` 並簽章，最後部署到 GitHub Pages。

已經發佈的版本不會重新製作。清單每週重新簽章時，沿用原本的檔案。同一個版本的內容改變時，會拒絕發佈。

```
market.json                    設定：網址、market-tool 的版本、每份清單
lists/<清單>/plugins/<id>.json  每個插件一個檔案
pages/                         供使用者瀏覽的網頁
scripts/                       CI 使用的指令稿
.github/workflows/review.yml          PR：製作插件包並產生審查報告，沒有任何權限
.github/workflows/review-comment.yml  把報告留言在 PR；清單開啟 autoApprove 時自動合併
.github/workflows/publish.yml         main：簽章和發佈
```

## 架設步驟

產生金鑰需要一台安裝 Swift 6 的電腦，支援 macOS 和 Linux。

1. 以這個範本建立一個新的公開儲存庫。
2. 產生簽章用的金鑰：

   ```sh
   git clone https://github.com/HuJK/indium-download-manager
   cd indium-download-manager/Packages/DMKit
   swift run market-tool keygen
   ```

   指令會輸出 `private`、`public` 和 `fingerprint`。私鑰不能放進任何儲存庫。存入 GitHub 的 secret 之後無法再讀取，因此必須另外備份。
3. 在 GitHub 完成以下的設定：
   - 在 Settings → Pages，把 Source 設為 **GitHub Actions**。
   - 在 Settings → Environments → `github-pages`，替每份清單加入一個 secret，內容是該清單的私鑰，名稱和 `market.json` 的 `signingKeySecret` 相同。
     Deployment branches 只保留 `main`。
   - 保護 `main` 分支，只允許維護者合併。
4. 依照下一節的說明修改 `market.json`。
5. 刪除 `lists/index/plugins/example.json`。這個範例指向不存在的儲存庫。
6. 推送到 `main`。完成後，網頁位於 `https://OWNER.github.io/REPO/`，清單位於 `https://OWNER.github.io/REPO/index.json`。
7. 把**網頁的網址**提供給使用者。使用者可以在完整版 App 的「設定 → 更新源 → +」貼上網址，也可以按下網頁上的「加入更新源」。App 會顯示公鑰的指紋。維護者應該另外以其他方式公布指紋，讓使用者比對。

## market.json

| 欄位 | 說明 |
|---|---|
| `homepage` | 插件目錄的首頁，顯示在網頁底部 |
| `siteURL` | 發佈清單的網址。CI 從這裡下載目前的清單來比對，確保沒有插件消失，也沒有已發佈的版本被更換 |
| `bundleURLs` | 插件包的下載網址，App 依照順序嘗試。`{list}`、`{id}`、`{version}` 和 `{sha256}` 會替換成實際的值。預設是這個儲存庫的 release |
| `serialOffset` | 清單序號的調整值，見 [serial](#serial) |
| `tool.repo`、`tool.commit` | `market-tool` 的儲存庫和固定的 commit。CI 每次都從原始碼編譯 |
| `signingEnvironment` | 選填，存放簽章私鑰的 environment，預設是 `github-pages` |
| `pagesRepo` | 選填，格式是 `owner/repo`。網頁要放在另一個儲存庫時使用，見[把網頁放在另一個儲存庫](#把網頁放在另一個儲存庫) |
| `lists` | 所有的清單，每份清單一個項目 |

每份清單有以下的欄位：

| 欄位 | 說明 |
|---|---|
| `name` | 清單的名稱，由小寫英文字母和數字組成。對應的資料夾是 `lists/<name>/`，發佈的檔名是 `<name>.json` |
| `id`、`title`、`description` | 插件目錄的識別名稱、標題和說明。每份清單的 `id` 必須不同，而且上線之後不能更改 |
| `publicKey` | 清單的公鑰 |
| `signingKeySecret` | 存放私鑰的 secret 名稱。每份清單的工作只能取得自己的私鑰 |
| `accepts` | 接受的插件類型。`"build"` 是由插件目錄從原始碼製作的插件，`"prebuilt"` 是由作者編譯的插件。省略時只接受 `build` |
| `prebuiltNeedsSource` | 設為 `true` 時，由作者編譯的插件也必須公開原始碼 |
| `autoApprove` | 設為 `true` 時，由同一位作者簽署、而且沒有增加權限的更新會自動合併。預設需要人工審查 |
| `maxBundleMiB` | 插件包的大小上限，單位是 MiB。預設是 64，最多 256，這也是 App 的上限 |
| `expiresDays` | 清單的有效天數，預設是 30。清單每週重新簽章一次，因此必須大於 7 |
| `previousPublicKey` | 舊的公鑰，只在更換金鑰後的第一次發佈時填寫 |

要增加清單時，在 `lists` 加入一個項目，並建立 `lists/<name>/plugins/` 資料夾。

**CI 無法負擔編譯的工作時**，可以在 `accepts` 加入 `"prebuilt"`。這時 CI 只下載和檢查檔案，不執行編譯。缺點是沒有人確認檔案和原始碼是否一致。

**使用 `autoApprove` 時的限制**：如果 `main` 分支設定了必須有人核准，自動合併會失敗。

## 審查指南

第一次貢獻的人提出 PR 時，維護者必須先按下「Approve and run」，CI 才會執行。

報告會標示審查的等級：

- **輕量審查**：沒有增加權限，而且只使用 `js` runtime。只需要檢查原始碼的差異，重點是有沒有連到新的主機，以及有沒有混淆過的程式碼。
- **完整審查**：新的插件、權限增加、更換儲存庫、使用 `js` 以外的 runtime、使用 socket、守護進程，以及所有由作者編譯的檔案。

審查的步驟如下：

1. 打開報告裡的比較連結，檢查原始碼的差異。相依套件和鎖定檔也是程式碼的一部分，同樣需要檢查。
2. 對照權限。程式實際連線的主機都必須列出，而且範圍不能過大，例如使用 `*`。
3. 檢查 `indium-build.json` 的編譯指令是否合理。
4. 檢查授權是否允許重新散布。
5. 對於由作者編譯的插件，**合併代表信任作者**。報告包含插件包的檔案清單，更新時還有新舊內容的差異。
6. 對於不公開原始碼的插件，檢查 README 是否說明連線的伺服器和送出的資料。不接受刻意混淆的程式碼。
7. 對於守護進程，檢查是否**遵守每個任務的防火牆**，詳情見下一節。

### 守護進程和任務的防火牆

守護進程用一支程式服務所有的任務。App 只知道某個插件正在連線，無法判斷連線屬於哪個任務。因此 App 以 `firewall` 參數把任務的規則交給程式，由程式自己套用。App 能夠阻擋的只有整個 App 和整個插件這兩層，**任務這一層必須由插件遵守，也只有審查能夠確認**。沒有遵守的插件不能上架。

審查時檢查以下的項目：

- `parameters` 的宣告包含 `firewall`，而且程式確實使用收到的規則。
- 替任務建立的**每一條**連線都套用該任務的規則，包括 TCP、UDP、網域查詢、重新導向之後的位址，以及由程式庫或外部程式建立的連線。
- 任務執行期間規則改變時（`update`），立即套用新的規則。
- 無法解讀或套用規則時拒絕連線，不能視為放行。
- README 說明不屬於任何任務的共用連線（例如 DHT），包括用途和連線的對象。

守護進程的每次更新都需要完整審查，不能使用 `autoApprove`。上架之後發現沒有遵守規則時，依照下一節的方式下架或撤銷該版本。

這項要求從支援 `firewall` 參數的 Indium 版本開始適用。

如果 PR 更改了 `scripts/`、`.github/`、`pages/` 或 `market.json`，報告就是由 PR 自己的程式產生的，**不能信任**，必須逐行檢查。

**標示為「已核對原始碼」**：由作者編譯而且公開原始碼的插件，維護者或維護者信任的人依照原始碼編譯出相同的 `sha256` 之後，可以在插件的檔案加上：

```json
"verified": { "sha256": "…64 碼…", "by": "核對的人" }
```

這項標示只適用於該檔案，新的版本需要重新核對。

## 下架與撤銷

上架過的插件會**永遠保留在清單裡**，不能刪除登錄檔。下架和撤銷舊版本都是更改登錄檔的 `minimumVersion`：

- **下架**：設為 `"minimumVersion": "inf"`。所有版本都會撤銷，清單裡仍然保留這個項目，但不能再下載。
- **說明原因**：填寫 `"revocationReason": "發現惡意腳本"`。這個欄位是選填的，最多 300 字，App 會在提醒中顯示。
- **修正之後恢復**：作者以 PR 提交新版本（更改 `commit`），並把 `minimumVersion` 改為已經修正的版本號，例如 `"1.2.1"`。較舊的版本都視為撤銷。

```json
{
  "authorKey": "ssh-ed25519 AAAA…",
  "commit": "已修正版本的 commit",
  "minimumVersion": "1.2.1",
  "repo": "https://github.com/OWNER/bad-plugin",
  "revocationReason": "1.2.0 會把登入資料寫進紀錄檔"
}
```

App 每次下載清單後都會保存，直到下一次下載時覆蓋。版本低於 `minimumVersion` 的插件不能再從插件目錄或安裝檔安裝。
已經安裝的插件仍然可以使用，App 會提醒使用者該插件已經下架，或該版本已經撤銷，並顯示原因。是否移除由使用者決定。
App 在打開「插件管理」時重新下載清單，在打開「插件」分頁時則是每幾小時下載一次。

不能刪除登錄檔的原因是，刪除之後清單裡就沒有這個項目，App 也就無法得知插件已經撤銷。`publish` 會下載網站上目前的清單（`market.json` 的 `siteURL`）來比對，
缺少任何一個項目時都會拒絕發佈。審查報告也會把刪除標示為失敗。

## 其他設定

### 把網頁放在另一個儲存庫

插件目錄是大型網站的一部分，或網址要使用組織的根網域時，可以把網頁放在另一個儲存庫。在 `market.json` 填寫 `pagesRepo` 之後，`publish` 不再部署到自己的 Pages，
而是把整個網站推送到該儲存庫的 `main` 分支。該儲存庫的 Pages 必須設為從 `main` 部署。

- 需要該儲存庫的 deploy key，並允許寫入。私鑰放進簽章用的 environment，名稱是 `SITE_DEPLOY_KEY`。
- 需要自訂網頁時，加入 `site/build.py`，它會收到輸出的資料夾。沒有這個檔案時，使用 `pages/` 的內容。

### 鏡像

插件包由已經簽章的清單驗證，所以可以放在任何地方，例如供中國大陸使用者下載的空間。把相同的檔案放到該處，再把網址加入 `bundleURLs`。

### serial

`serial` 是清單的序號，由 workflow 的執行編號加上 `market.json` 的 `serialOffset` 得出。App 會拒絕序號比先前更小的清單。刪除並重建 publish workflow 時，執行編號會從 1 重新開始；搬到新的儲存庫時也是如此。這兩種情況都必須把 `serialOffset` 設為大於最後一次發佈的序號。

### 更換金鑰

每份清單有獨立的金鑰。金鑰外洩時，依照以下的步驟更換：立即刪除該 secret，產生新的金鑰，更新 `market.json` 裡該清單的 `publicKey` 和 secret
（第一次發佈時在 `previousPublicKey` 填寫舊的公鑰），再重新發佈，並通知使用者移除舊的插件目錄，以新的公鑰重新加入。新清單的序號仍然必須大於舊的清單。在同一個儲存庫裡，執行編號會繼續增加，通常不需要處理；搬到新的儲存庫時則需要設定 `serialOffset`。

## 安全設計摘要

- 每個版本都必須有作者的簽章，而且必須使用同一把金鑰。App 也會檢查簽章，因此即使插件目錄遭到入侵，也無法更換已經安裝的插件。
- 插件的編譯指令屬於不受信任的程式碼，在容器裡執行，該工作沒有 secret，只有讀取的權限。`review.yml` 不能改成使用 `pull_request_target`。
- 對於由作者編譯的檔案，CI 只下載、比對和列出內容，不會執行。
- 擁有簽章金鑰的工作不執行任何插件的程式碼。每個工作都從固定的 commit 重新編譯 `market-tool`。
- 自動合併的工作只把 PR 當成資料讀取，而且報告裡的插件包必須和作者簽署的完全相同。
- `publish` 一次只執行一個，舊的序號不會覆蓋新的序號。
- 清單有期限，每週自動重新簽章。
- 正式使用時，建議把 workflow 使用的 actions 也固定到 commit SHA。
