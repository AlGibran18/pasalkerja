import AxeBuilder from "@axe-core/playwright";
import { expect, type Page } from "@playwright/test";

/** Collect what the browser complains about, blocked by the security policy included. */
export function complaints(page: Page): string[] {
  const errors: string[] = [];
  page.on("pageerror", (error) => errors.push(error.message));
  page.on("console", (message) => {
    if (message.type() === "error") errors.push(message.text());
  });
  return errors;
}

export async function expectFitAndAccessible(page: Page, width: number, state: string) {
  const size = await page.evaluate(() => document.documentElement.scrollWidth);
  expect(size, state).toBe(width);
  const { violations } = await new AxeBuilder({ page }).analyze();
  expect(
    violations.map(({ id, nodes }) => [id, nodes[0]?.html]),
    state,
  ).toEqual([]);
}
