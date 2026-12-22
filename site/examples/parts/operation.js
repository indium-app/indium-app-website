indium.operation.onResolve(async (input) => {
  const info = await (await fetch(input)).json(); // { "name": "big.iso", "parts": ["https://…", …] }
  return {
    tasks: [{ name: info.name, request: input, engine: 'self', options: { parts: info.parts } }],
  };
});
