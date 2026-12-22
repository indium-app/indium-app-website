// 這支程式跑在網頁裡，碰得到網頁的內容，碰不到 indium。用 host.post 把資料交給操作邏輯。
host.post({ pictures: document.images.length });
