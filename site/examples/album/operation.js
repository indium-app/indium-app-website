indium.operation.onResolve(async (input, options) => {
  // input 是使用者貼的連結：https://photos.example/album/42
  const id = new URL(input).pathname.split('/')[2];
  const response = await fetch(`https://photos.example/api/album/${id}`);
  if (response.status === 404) throw new MessageError('找不到這本相簿，可能已經刪除了。');
  if (!response.ok) throw new Error(`HTTP ${response.status}`);

  const album = await response.json();
  return {
    name: album.title,
    tasks: album.photos.map((photo) => ({
      name: photo.name,
      request: { url: photo[options.size || 'large'], headers: { Referer: input } },
    })),
  };
});
