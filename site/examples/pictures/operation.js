indium.on('message', async (e) => {
  if (e.tab.active) await indium.browser.setBadge('grab', String(e.data.pictures));
});

indium.on('toolbar', async (e) => {
  // This function runs in the page: its result has to fit in JSON, and it can't see the variables out here.
  const urls = await e.tab.evaluate(() =>
    [...new Set([...document.images].map((image) => image.currentSrc))].filter((url) => url.startsWith('http')));
  if (!urls.length) return;
  await indium.tasks.create({
    name: e.tab.title || 'Pictures',
    folder: true,
    origin: e.tab.url,
    files: urls.map((url) => ({ request: { url, headers: { Referer: e.tab.url } } })),
  });
});
