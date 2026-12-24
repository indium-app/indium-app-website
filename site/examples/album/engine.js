indium.engine.onAdd(async (request, options) => {
  // request.url is the link the user pasted: https://photos.example/album/42
  const id = new URL(request.url).pathname.split('/')[2];
  const response = await fetch(`https://photos.example/api/album/${id}`);
  if (response.status === 404) throw new MessageError("This album wasn't found. It may have been deleted.");
  if (!response.ok) throw new Error(`HTTP ${response.status}`);

  const album = await response.json();
  return {
    name: album.title,
    files: album.photos.map((photo) => ({
      name: photo.name,
      request: { url: photo[options.size || 'large'], headers: { Referer: request.url } },
    })),
  };
});
