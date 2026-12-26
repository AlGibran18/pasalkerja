/** The demo lives in a folder of its site, so every address starts with that folder. */
const BASE = import.meta.env.BASE_URL;

/** On the site of the demo a page is a folder, and the address of a folder ends with a slash. */
export function address(path: string): string {
  const folder = import.meta.env.MODE === "demo" && path !== "/" && !path.includes(".");
  return BASE + path.slice(1) + (folder ? "/" : "");
}

export function currentPath(): string {
  const path = window.location.pathname;
  const inside = path.startsWith(BASE) ? path.slice(BASE.length) : "";
  return `/${inside.replace(/\/$/, "")}`;
}
