// Open every page of the built site and fail on accessibility faults, script
// errors or pages wider than the screen. Usage: npm run check -- <site folder>
import { createServer } from "node:http";
import { readFile } from "node:fs/promises";
import { createRequire } from "node:module";
import path from "node:path";
import { chromium } from "playwright-core";

const site = path.resolve(process.argv[2] ?? "../../site");
const base = "/Ontology-StarterKit/";
const types = { ".html": "text/html", ".css": "text/css", ".js": "text/javascript", ".json": "application/json", ".svg": "image/svg+xml", ".png": "image/png", ".woff2": "font/woff2" };
const axe = await readFile(createRequire(import.meta.url).resolve("axe-core/axe.min.js"), "utf8");

const server = createServer(async (request, response) => {
  let file = path.join(site, decodeURIComponent(new URL(request.url, "http://x").pathname).slice(base.length));
  if (!path.extname(file)) file = path.join(file, "index.html");
  const send = async (name, status) => {
    const body = await readFile(name);
    response.writeHead(status, { "content-type": types[path.extname(name)] ?? "text/plain" }).end(body);
  };
  await send(file, 200).catch(() => send(path.join(site, "404.html"), 404));
}).listen(0, "127.0.0.1");
await new Promise(resolve => server.once("listening", resolve));

const sitemap = await readFile(path.join(site, "sitemap.xml"), "utf8");
const pages = [...sitemap.matchAll(/<loc>[^<]*?\/Ontology-StarterKit\/([^<]*)<\/loc>/g)].map(match => match[1]);
pages.push("no-such-page/");
const views = [
  { name: "desktop", viewport: { width: 1440, height: 900 } },
  { name: "desktop dark", viewport: { width: 1440, height: 900 }, colorScheme: "dark" },
  { name: "phone", viewport: { width: 375, height: 812 }, isMobile: true, hasTouch: true },
  { name: "phone dark", viewport: { width: 375, height: 812 }, isMobile: true, hasTouch: true, colorScheme: "dark" },
  { name: "small window", viewport: { width: 320, height: 640 } },
];

const browser = await chromium.launch(process.env.CHROME_PATH ? { executablePath: process.env.CHROME_PATH } : { channel: "chrome" });
const faults = [];
await Promise.all(views.map(async ({ name, ...options }) => {
  const context = await browser.newContext(options);
  // The theme asks GitHub for the star count. The check must not depend on it.
  await context.route(url => url.hostname !== "127.0.0.1", route => route.abort());
  for (const page of pages) {
    const tab = await context.newPage();
    tab.on("pageerror", error => faults.push(`${name} /${page}: ${error}`));
    await tab.goto(`http://127.0.0.1:${server.address().port}${base}${page}`, { waitUntil: "load" });
    await tab.evaluate(axe);
    const { violations, wide } = await tab.evaluate(async () => ({
      violations: (await axe.run({ runOnly: ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa"] })).violations
        .map(rule => `${rule.id} (${rule.nodes.length}): ${rule.nodes[0].target} ${rule.nodes[0].failureSummary.replace(/\s+/g, " ")}`),
      wide: document.documentElement.scrollWidth > innerWidth,
    }));
    faults.push(...violations.map(fault => `${name} /${page}: ${fault}`));
    if (wide) faults.push(`${name} /${page}: wider than the screen`);
    await tab.close();
  }
}));
await browser.close();
server.close();
console.log(faults.length ? faults.join("\n") : `${pages.length} pages passed in ${views.length} views`);
process.exitCode = faults.length ? 1 : 0;
