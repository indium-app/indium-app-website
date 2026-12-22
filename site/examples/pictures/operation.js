indium.on('message', async (e) => {
  if (e.tab.active) await indium.browser.setBadge('grab', String(e.data.pictures));
});

indium.on('toolbar', async (e) => {
  // 這個函式會送進網頁執行，結果要能轉成 JSON；外面的變數看不到。
  const urls = await e.tab.evaluate(() =>
    [...new Set([...document.images].map((image) => image.currentSrc))].filter((url) => url.startsWith('http')));
  if (!urls.length) return;
  await indium.tasks.create({
    name: e.tab.title || '圖片',
    folder: true,
    origin: e.tab.url,
    files: urls.map((url) => ({ request: { url, headers: { Referer: e.tab.url } } })),
  });
});
