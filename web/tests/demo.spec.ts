import { expect, test } from "@playwright/test";
import demo from "../src/demo.json" with { type: "json" };
import { complaints, expectFitAndAccessible } from "./check";

const HOME = "/pasalkerja/";
const [contract] = demo.entries;
const last = demo.entries.at(-1);
if (!contract || !last) throw new Error("the demo is empty");
const DATE = "Tanggal kejadian";

test("the answer follows the date without a server", async ({ page }) => {
  const requests: string[] = [];
  page.on("request", (request) => requests.push(request.url()));
  await page.goto(HOME);
  const date = page.getByLabel(DATE, { exact: true });
  for (const { end, start, answer } of contract.answers) {
    for (const day of [start, end ?? "2030-01-01"]) {
      await date.fill(day);
      await expect(page.getByRole("heading", { name: answer.text, exact: true })).toBeVisible();
    }
  }
  await date.fill("2020-12-01");
  await expect(page.getByText("tidak menyimpan jawaban untuk tanggal itu")).toBeVisible();
  expect(requests.filter((url) => !url.startsWith("http://localhost:8124/pasalkerja/"))).toEqual(
    [],
  );
  expect(requests.filter((url) => url.endsWith("/ask"))).toEqual([]);
});

test("another question can be chosen with the keyboard", async ({ page }) => {
  await page.goto(HOME);
  await page.getByRole("button", { name: "Ganti pertanyaan" }).focus();
  await page.keyboard.press("Enter");
  await expect(page.locator(".choices li")).toHaveCount(demo.entries.length);
  await page.getByRole("button", { name: last.question }).press("Enter");
  await expect(page.locator(".chosen")).toHaveText(last.question);
  await expect(page.locator(".choices")).toBeHidden();
});

test("a stored answer with a known mistake has a warning", async ({ page }) => {
  await page.goto(HOME);
  await page.getByRole("button", { name: "Ganti pertanyaan" }).click();
  await page.getByRole("button", { name: /^Anak outsourcing/ }).click();
  await page.getByLabel(DATE, { exact: true }).fill("2021-06-01");
  await expect(page.locator(".warning")).toContainText("Jawaban ini keliru");
  await page.getByLabel(DATE, { exact: true }).fill("2026-12-01");
  await expect(page.locator(".warning")).toHaveCount(0);
});

test("a contract that still runs shows both rules", async ({ page }) => {
  await page.goto(HOME);
  await page.getByLabel("Masih berjalan sampai sekarang").check();
  await expect(page.getByText(demo.note)).toBeVisible();
  await expect(page.locator(".half")).toHaveCount(2);
});

test("every page opens at its own address, and the quote is marked", async ({ page }) => {
  for (const name of ["Bandingkan", "Evaluasi", "Tentang"]) {
    await page.goto(HOME);
    await page.getByRole("link", { name, exact: true }).click();
    await expect(page).toHaveURL(`${HOME}${name.toLowerCase()}/`);
    const title = await page.locator("h1").textContent();
    await page.reload();
    await expect(page.locator("h1")).toHaveText(title ?? "");
  }
  await page.goto(`${HOME}bandingkan/`);
  await expect(page.locator(".half")).toHaveCount(2);
  await expect(page.locator(".mark").first()).toBeAttached();
  await page.getByLabel("Tanggal pertama").fill("2020-12-01");
  await expect(page.getByText("tidak menyimpan jawaban untuk tanggal itu")).toBeVisible();
});

for (const width of [360, 768, 1440]) {
  test(`the demo fits and is accessible at ${width}`, async ({ page }) => {
    const errors = complaints(page);
    await page.setViewportSize({ width, height: 900 });
    await page.emulateMedia({ reducedMotion: "reduce" });
    await page.goto(HOME);
    await expect(page.locator(".mark").first()).toBeVisible();
    await expectFitAndAccessible(page, width, "answer");
    await page.getByRole("button", { name: "Ganti pertanyaan" }).click();
    await expectFitAndAccessible(page, width, "questions");
    await page.getByLabel(DATE, { exact: true }).fill("2020-12-01");
    await expectFitAndAccessible(page, width, "missing");
    for (const name of ["bandingkan", "evaluasi", "tentang"]) {
      await page.goto(`${HOME}${name}/`);
      await expectFitAndAccessible(page, width, name);
    }
    expect(errors).toEqual([]);
  });
}
