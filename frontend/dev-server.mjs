import { createServer } from "node:http";
import { readFile } from "node:fs/promises";
import { fileURLToPath } from "node:url";
import { build } from "esbuild-wasm";

const port = Number(process.env.PORT ?? 5173);
const root = new URL(".", import.meta.url);
const rootPath = fileURLToPath(root);
await build({
  entryPoints: [`${rootPath}/src/main.tsx`],
  bundle: true,
  format: "esm",
  outfile: `${rootPath}/dist/app.js`,
  loader: { ".css": "css" },
  sourcemap: "inline",
  jsx: "automatic",
});

const server = createServer(async (request, response) => {
  const path = request.url === "/app.js" ? "./dist/app.js" : request.url === "/app.css" ? "./dist/app.css" : null;
  if (path) {
    const content = await readFile(new URL(path, root));
    response.writeHead(200, { "Content-Type": path.endsWith(".css") ? "text/css" : "application/javascript" });
    response.end(content);
    return;
  }
  const html = await readFile(new URL("./index.html", root), "utf8");
  const document = html.replace('<script type="module" src="/src/main.tsx"></script>', '<link rel="stylesheet" href="/app.css"><script type="module" src="/app.js"></script>');
  response.writeHead(200, { "Content-Type": "text/html" });
  response.end(document);
});

server.listen(port, "0.0.0.0", () => {
  console.log(`React app running at http://localhost:${port}`);
});
