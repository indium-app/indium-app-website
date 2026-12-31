---
title: 更新紀錄
description: Indium 每一版改了什麼。
---
# 更新紀錄

## 0.4.2 alpha

2027-01-01・[GitHub](https://github.com/HuJK/indium-download-manager/releases/tag/v0.4.2-alpha)

- 移除插件後，除了下載好的檔案，什麼都不會留下。在 0.4.0 和 0.4.1，它的紀錄、儲存的資料和登入有時會被寫回來，重裝之後又接著用。用這兩版移除過插件、想確定清乾淨的話，用 0.4.2 裝回來，再移除一次。
- 移除插件時，它的視窗和設定頁會一起關掉。
- Android：打開 App 之後還沒用過的插件，移除時也會刪掉它的網站資料。

## 0.4.1 alpha

2026-12-31・[GitHub](https://github.com/HuJK/indium-download-manager/releases/tag/v0.4.1-alpha)

- 更新插件用的 Linux 環境：用到計時器的程式不會再卡住，由執行緒結束的程式也會正確回報結束。
- 最後一個「新增下載」視窗正在關閉時送來的連結，不會再不見。
- 修正一種插件移除後，資料夾又出現的情況。
- 插件目錄裡的插件，可以從它的設定頁檢舉。
- 「關於」加上隱私權政策。
- Android 的安裝檔可以[從原始碼重現編譯](https://github.com/HuJK/indium-download-manager/blob/main/Android/README.md)，每個位元組都相同。

## 0.4.0 alpha

2026-12-30・[GitHub](https://github.com/HuJK/indium-download-manager/releases/tag/v0.4.0-alpha)

- 第一個公開的版本，支援 iPhone、iPad、Android、macOS、Windows 和 Linux。
