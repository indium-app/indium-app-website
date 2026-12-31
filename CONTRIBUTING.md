# 上架說明

這一頁說明如何把插件上架到這個插件目錄，以及之後的更新和下架。上架的流程由 `market-tool` 執行：它會編譯插件、以作者的金鑰簽章，並向插件目錄的儲存庫提出 pull request（以下簡稱 PR）。維護者審查並合併之後，插件就會出現在插件目錄裡。

```sh
market-tool publish ./my-plugin --store indium-app/indium-app-website --list extra --key ~/.ssh/indium-release.pub
```

`extra` 是清單的名稱，另一份清單是 `se`。兩者的差別見[兩份清單](#兩份清單)。

## 兩份清單

官方插件目錄分成兩份清單。兩份清單都只接受公開原始碼、而且由插件目錄重新編譯的插件：

| `--list` | 網頁 | 內容 |
|---|---|---|
| `extra` | [插件商店(Extra)](https://indium-app.github.io/extra/) | 接受所有的插件 |
| `se` | [插件列表(SE)](https://indium-app.github.io/se/) | 適合 App Store 的插件。Indium SE 只會顯示這份清單 |

插件的完整 id 包含清單的名稱。因此插件更換清單之後，使用者必須重新安裝。

編譯需要大量資源，或不公開原始碼的插件，不能上架到官方插件目錄，但可以上架到[其他人架設的插件目錄](README.md)。

## 首次上架的準備

1. **公開的 git 儲存庫**，根目錄或某個子資料夾裡有 `plugin.json`。
2. **發佈專用的金鑰**，用來簽署插件的每一個版本：

   ```sh
   ssh-keygen -t ed25519 -f ~/.ssh/indium-release
   ```

   **私鑰必須備份。** App 只接受以同一把金鑰簽署的更新，金鑰遺失後無法更換。不要使用平常簽署 commit 的金鑰，也不要把私鑰放進 CI。
3. **需要的工具**：`git`、GitHub 的 [`gh`](https://cli.github.com)（需要先執行 `gh auth login`）、`jq` 和 Swift 6，支援 macOS 和 Linux。需要編譯的插件還要安裝 Docker。
   `market-tool` 由這個儲存庫裡的指令編譯，輸出的最後一行是執行檔的位置：

   ```sh
   scripts/install-market-tool.sh
   ```

## 發佈和更新

發佈新版本時，先更改 `plugin.json` 的 `version`，再 commit、push，並執行本頁開頭的指令。這個指令依序執行以下的步驟：

1. 用 commit 裡的檔案製作插件包，並計算 sha256。
2. 建立一個包含這個雜湊值的 commit，以作者的金鑰簽署，並加上標籤 `v<版本>`。插件位於子資料夾時，標籤是 `<id>-v<版本>`。這個 commit 不會加入作者的分支。
3. 列出接下來要執行的動作，並詢問是否繼續。
4. 推送標籤，並向這個儲存庫提出 PR。

PR 只會加入一個檔案 `lists/<清單>/plugins/<id>.json`。更新插件時，只會更改其中的 `commit`：

```json
{
  "authorKey": "ssh-ed25519 AAAA…",
  "commit": "發佈用 commit 的 40 碼 SHA",
  "repo": "https://github.com/you/my-plugin"
}
```

CI 會重新製作一次插件包、驗證簽章，並把報告留言在 PR 上。

- 已經發佈的版本不能更換內容。發現錯誤時，必須發佈新的版本。
- 以下的更新會再次徵求使用者同意：需要更多權限、改為由作者自行編譯，或改為不公開原始碼。
- 清單開啟 `autoApprove` 時，以同一把金鑰簽署、而且沒有增加權限的更新會自動合併。

## 插件的三種類型

插件依照編譯的方式分成三種。作者需要準備的內容和使用者看到的標示各不相同：

| 類型 | 作者需要準備 | 插件目錄執行的工作 | 使用者看到的標示 |
|---|---|---|---|
| 原始碼就是成品（JavaScript） | 不需要額外的檔案 | 依照作者的 commit 打包，並比對雜湊值 | 從原始碼編譯 |
| [需要編譯的插件](#需要編譯的插件) | `indium-build.json` | 在相同的容器裡重新編譯，並比對雜湊值 | 從原始碼編譯 |
| [由作者編譯的插件](#由作者編譯的插件) | 編譯完成的檔案，並在指令加上 `--prebuilt` | 下載並比對雜湊值，不重新編譯 | 「未核對原始碼」或「未公開原始碼」 |

每份清單接受的類型寫在 `market.json` 的 `accepts`。`build` 代表前兩種，`prebuilt` 代表第三種。沒有指定時，只接受 `build`。

## 需要編譯的插件

這類插件需要在資料夾裡放置 `indium-build.json`，說明編譯的方式。作者的電腦和插件目錄的 CI 都依照這個檔案編譯，兩邊的結果必須完全相同：

```json
{
  "image": "docker.io/library/node@sha256:<64 碼>",
  "command": "npm ci --ignore-scripts && npm run build",
  "outputDir": "dist"
}
```

| 欄位 | 說明 |
|---|---|
| `image` | 用來編譯的容器映像，必須以 `@sha256:` 指定，不接受標籤。可以用 `docker buildx imagetools inspect node:22-slim` 查詢 `Digest` |
| `command` | 編譯的指令，以 `sh` 在插件的資料夾裡執行 |
| `outputDir` | 編譯完成的插件包所在的資料夾，預設是 `.`。`plugin.json` 必須位於這個資料夾的最上層 |
| `include` | 只包含這些路徑。`outputDir` 是 `.` 時通常需要指定，否則 `node_modules` 也會包含在內。插件有翻譯時，必須列出 `locales` |
| `clean` | 編譯之前先刪除的路徑，預設是 `outputDir`。`outputDir` 是 `.` 時必須指定 |
| `platform` | `linux/amd64` 或 `linux/arm64`。CI 使用 amd64，編譯的結果和平台有關時必須指定 |

不需要編譯、只想包含部分檔案的插件，可以只寫 `include`。

提出 PR 之前，應該確認編譯的結果可以重現。執行以下的指令兩次，輸出的 `sha256` 必須相同：

```sh
market-tool build ./my-plugin --out /tmp/test.tar
```

結果不同時，常見的原因有四種：沒有鎖定相依套件的版本（應該使用 `npm ci`）、編譯時下載了會改變的內容、編譯結果包含亂數或時間，或在 Mac 上編譯成 arm64。
`SOURCE_DATE_EPOCH`、時區和語系已經固定。編譯環境裡沒有 `.git`，因此版本號必須從檔案讀取。

## 由作者編譯的插件

作者可以提供自己編譯完成的檔案，由插件目錄直接發佈：

```sh
market-tool publish ./my-plugin --prebuilt ./out --store indium-app/indium-app-website --list extra --key ~/.ssh/indium-release.pub
```

- `./out` 是編譯完成的資料夾，或以 `market-tool pack` 打包的檔案。`plugin.json` 必須位於最上層。
- 檔案會放進作者儲存庫的 GitHub release，插件目錄另外保存一份供 App 下載。
- 其他人依照公開的原始碼編譯出相同的檔案之後，維護者可以把插件標示為「已核對原始碼」。

不公開原始碼的插件需要再加上 `--closed-source`。儲存庫本身仍然必須公開，並在 `README.md` 說明以下的內容：插件連線的伺服器、送出的資料、是否需要帳號或付費，以及聯絡方式。
程式碼可以壓縮，但不能刻意混淆。**提出 PR 即表示同意這個插件目錄重新散布該檔案。**

插件可以使用任何授權。使用 `indium.*` 的函式不會要求插件公開原始碼，詳情見 App 原始碼的 `LICENSE.PLUGINS.md`。

## 審查的項目

維護者會檢查以下的項目：

- 程式的行為和插件的說明一致。
- 只宣告必要的權限。只有確實需要連到任意網站時，`network` 才能使用 `*`。
- 使用其他人的作品時，授權允許重新散布。
- 沒有刻意混淆的程式碼。
- **守護進程必須遵守每個任務的防火牆。** 替任務建立的每一條連線都必須套用 `firewall` 參數的規則，包括 UDP、網域查詢、重新導向，以及程式庫建立的連線。規則在任務執行期間改變時，必須立即套用。無法解讀規則時，必須拒絕連線。不屬於任何任務的連線（例如 DHT）應該在 README 裡說明。

一個 PR 只能包含一個插件，而且不能更改 `scripts/`、`.github/`、`pages/` 和 `market.json`。

## 下架

要下架插件時，提出 PR，在插件的檔案加上 `"minimumVersion": "inf"`，並可以用 `"revocationReason"` 說明原因。只需要撤銷舊版本時，`minimumVersion` 填寫已經修正的版本號。
不要刪除檔案，否則 App 無法得知插件已經下架。已經安裝的插件仍然可以使用，App 會提醒使用者。

## 金鑰遺失

已經上架的插件不能更換金鑰。金鑰遺失時，必須以新的金鑰和新的 `id` 重新上架，並把舊的插件下架，在 `revocationReason` 填寫新插件的名稱。私鑰外洩時的處理方式相同，而且應該立即下架。

## 上架其他人的 Gopeed 擴充和使用者腳本

Gopeed 擴充和使用者腳本可以由原作者以外的人移植上架，不需要更改原作者的檔案，由移植的人簽章。首先確認授權允許重新散布，再 fork 原作者的儲存庫，並撰寫一個登錄檔。和一般的登錄檔相比，內容多了 `port`：

```json
{
  "repo": "https://github.com/OWNER/gopeed-extension-xxx",
  "commit": "0000000000000000000000000000000000000000",
  "authorKey": "ssh-ed25519 AAAA…",
  "port": {
    "compat": "gopeed@2",
    "author": "原作者",
    "summary": "一行說明",
    "permissions": { "network": ["api.xxx.com"], "tasks": true },
    "build": { "include": ["manifest.json", "dist"] }
  }
}
```

接著在 fork 裡簽署一個版本，指令會自動填入 `commit`：

```sh
market-tool release ./gopeed-extension-xxx --entry lists/extra/plugins/xxx.json --key ~/.ssh/indium-release.pub --out ./out
```

最後把標籤推送到 fork，把 `out/xxx.json` 放回 `lists/extra/plugins/`，並提出 PR。

| `port` 的欄位 | 說明 |
|---|---|
| `compat` | `gopeed@2` 或 `userscript@1` |
| `permissions` | 需要的權限，由移植的人從程式碼整理。使用者腳本可以參考 `@connect`，`@connect example.com` 對應到 `*.example.com` |
| `name`、`summary`、`author`、`homepage`、`minAppVersion` | 插件的資訊，省略時使用原作者的內容 |
| `language`、`defaultLanguage`、`locales` | 原文的語言、預設的語言和翻譯。不確定原文的語言時，不要填寫 |
| `build` | `indium-build.json` 的內容。使用者腳本只能使用 `include`，內容是該 `.user.js` 檔 |
| `pins` | 使用者腳本的 `@require` 和 `@resource` 所使用檔案的雜湊值。網址後面已經有 `#sha256=…` 的項目不需要填寫 |

以下的指令會在報告裡列出需要填寫的 `pins`：

```sh
market-tool build ./my-script --entry lists/extra/plugins/xxx.json --out /tmp/test.tar --report report.md
```

## 不使用 `publish` 發佈

`market-tool release` 執行和 `publish` 相同的工作，但不會連線。標籤和 PR 由作者自行推送和提出。插件不在 GitHub 上，或編譯完成的檔案放在其他地方（使用 `--prebuilt-url`）時，適合使用這個指令。

## 常見的錯誤訊息

| 訊息 | 處理方式 |
|---|---|
| `commit your changes first` | 插件包由 commit 的內容製作，因此必須先 commit |
| `the tag v1.0.0 exists` | 這個版本已經發佈過，需要增加 `version`。上次發佈沒有完成時，可以執行 `git tag -d v1.0.0` 之後再試一次 |
| `this plugin is published with the author key …` | 必須使用首次上架時的金鑰 |
| `this list only takes plugins it can build from source` | 這份清單不接受由作者編譯的插件 |
| `The author signed the bundle …, but this one is …` | 插件目錄編譯的結果和作者簽署的不同，見[需要編譯的插件](#需要編譯的插件) |
| `a build command needs an "image" pinned by digest` | `image` 必須以 `@sha256:…` 指定 |
