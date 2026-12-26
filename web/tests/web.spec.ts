import AxeBuilder from "@axe-core/playwright";
import { expect, type Page, test } from "@playwright/test";
import evaluation from "../src/evaluation.json" with { type: "json" };
import examples from "../src/examples.json" with { type: "json" };

const [contract, , , certificate, holiday] = examples;
if (!contract || !certificate || !holiday) throw new Error("examples are missing");
const [old, current] = contract.answers;

type Body = { question: string; date: string; ongoing: boolean };

/** Answer `/ask` in place of the model, and keep what was asked. */
async function reply(page: Page, answer: (body: Body) => object) {
  const asked: Body[] = [];
  await page.route("/ask", async (route) => {
    const body = route.request().postDataJSON() as Body;
    asked.push(body);
    await route.fulfill(answer(body));
  });
  return asked;
}
const answers = (...list: unknown[]) => ({ json: { note: "", answers: list, disclaimer: "" } });
const inView = (page: Page) =>
  page
    .locator(".view")
    .first()
    .evaluate((view) => {
      const mark = view.querySelector(".mark")?.getBoundingClientRect();
      const box = view.getBoundingClientRect();
      return mark !== undefined && mark.top >= box.top && mark.bottom <= box.bottom;
    });

test("the first page shows a stored answer with its quote marked", async ({ page }) => {
  const asked = await reply(page, () => answers());
  await page.goto("/");
  await expect(page.getByText("Contoh jawaban tersimpan")).toBeVisible();
  await expect(page.getByRole("heading", { name: old?.text })).toBeVisible();
  await expect(page.locator(".mark").first()).toBeAttached();
  expect(await inView(page)).toBe(true);
  await expect(page.getByRole("link", { name: "Buka PDF" })).toHaveAttribute(
    "href",
    /^https:\/\/jdih\.kemnaker\.go\.id\/.+\.pdf#page=7$/,
  );
  await page.getByRole("button", { name: "Teks pasal" }).click();
  await expect(page.locator("mark")).toContainText("5 (lima) tahun");
  expect(asked).toEqual([]);
});

test("a question is sent with its date, and the answer replaces the example", async ({ page }) => {
  const asked = await reply(page, () => answers(certificate.answers[0]));
  await page.goto("/");
  await page.getByLabel("Pertanyaan").fill("Bolehkah ijazahku ditahan?");
  await page.getByLabel("Tanggal kejadian", { exact: true }).fill("2026-12-01");
  await expect(page.getByText("sudah berubah")).toBeVisible();
  await page.getByLabel("Pertanyaan").press("Enter");
  await expect(page.getByRole("heading", { name: certificate.answers[0]?.text })).toBeVisible();
  await expect(page.getByText("sudah berubah")).toBeHidden();
  await expect(page.getByText("Contoh jawaban tersimpan")).toBeHidden();
  expect(asked).toEqual([
    { question: "Bolehkah ijazahku ditahan?", date: "2026-12-01", ongoing: false },
  ]);
  const second = page.getByRole("button", { name: /ayat \(2\)/ });
  await second.click();
  await expect(second).toHaveAttribute("aria-pressed", "true");
});

test("a contract that still runs shows both rules", async ({ page }) => {
  const asked = await reply(page, () => ({
    json: { note: "Belum pasti: contoh.", answers: [old, current], disclaimer: "" },
  }));
  await page.goto("/");
  await page.getByLabel("Masih berjalan sampai sekarang").check();
  await page.getByRole("button", { name: "Cari jawaban" }).click();
  await expect(page.getByText("Belum pasti: contoh.")).toBeVisible();
  await expect(page.locator(".half")).toHaveCount(2);
  expect(asked[0]?.ongoing).toBe(true);
});

test("a refusal shows what was checked", async ({ page }) => {
  await page.goto("/");
  await page.getByRole("button", { name: holiday.label }).click();
  await expect(page.getByText("Tidak ada dasar yang cukup")).toBeVisible();
  await expect(page.locator(".checked li")).toHaveCount(8);
  await expect(page.getByLabel("Masih berjalan sampai sekarang")).toBeDisabled();
});

test("the timeline and the date field move together", async ({ page }) => {
  await page.goto("/");
  const slider = page.getByRole("slider");
  await slider.focus();
  await page.keyboard.press("ArrowRight");
  await expect(page.getByLabel("Tanggal kejadian", { exact: true })).toHaveValue("2025-03-04");
  await page.getByLabel("Tanggal kejadian", { exact: true }).fill("2021-06-01");
  await expect(slider).toHaveAttribute("aria-valuetext", "1 Juni 2021");
  await expect(page.locator(".bar.active")).toHaveText([/UU 13\/2003/, "UU 11/2020", "PP 35/2021"]);
});

test("no law name leaves a narrow timeline", async ({ page }) => {
  await page.setViewportSize({ width: 360, height: 800 });
  await page.goto("/");
  for (const day of ["2019-02-01", "2020-06-01", "2022-01-01", "2023-06-01", "2026-06-01"]) {
    await page.getByLabel("Tanggal kejadian", { exact: true }).fill(day);
    const name = await page.locator(".outside").boundingBox();
    const pin = await page.locator(".pin").boundingBox();
    if (!name || !pin) throw new Error("not shown");
    expect(name.x, day).toBeGreaterThan(0);
    expect(name.x + name.width < pin.x || name.x > pin.x + pin.width, day).toBe(true);
  }
});

for (const [name, response, message] of [
  ["limit", { status: 429, headers: { "Retry-After": "40" }, json: {} }, "dalam 40 detik"],
  ["day limit", { status: 429, headers: { "Retry-After": "7201" }, json: {} }, "dalam 3 jam"],
  ["busy model", { status: 503, json: { detail: "Model sibuk." } }, "Model sibuk."],
  ["wrong request", { status: 422, json: {} }, "tidak bisa dibaca"],
  ["broken server", { status: 500, body: "oops" }, "kesalahan di server"],
  ["broken answer", { status: 200, body: "oops" }, "tidak bisa dibaca"],
] as const) {
  test(`a failure is explained: ${name}`, async ({ page }) => {
    let failing = true;
    await reply(page, () => (failing ? response : answers(old)));
    await page.goto("/");
    await page.getByRole("button", { name: "Cari jawaban" }).click();
    await expect(page.locator(".result").getByRole("alert")).toContainText(message);
    failing = false;
    await page.getByRole("button", { name: "Coba lagi" }).click();
    await expect(page.getByRole("heading", { name: old?.text })).toBeVisible();
  });
}

test("a lost connection is explained", async ({ page }) => {
  await page.route("/ask", (route) => route.abort());
  await page.goto("/");
  await page.getByRole("button", { name: "Cari jawaban" }).click();
  await expect(page.getByText("Server tidak bisa dihubungi")).toBeVisible();
});

test("an empty question or date is not sent", async ({ page }) => {
  const asked = await reply(page, () => answers(old));
  await page.goto("/");
  await page.getByLabel("Pertanyaan").fill("?!");
  await page.getByRole("button", { name: "Cari jawaban" }).click();
  await expect(page.getByText("Tulis pertanyaannya dulu.")).toBeVisible();
  await expect(page.getByLabel("Pertanyaan")).toBeFocused();
  await page.getByLabel("Pertanyaan").fill("Boleh?");
  await page.getByLabel("Tanggal kejadian", { exact: true }).fill("");
  await page.getByRole("button", { name: "Cari jawaban" }).click();
  await expect(page.getByText("Isi tanggalnya dulu.")).toBeVisible();
  expect(asked).toEqual([]);
});

test("only the last of two questions is shown", async ({ page }) => {
  let first = true;
  await page.route("/ask", async (route) => {
    const slow = first;
    first = false;
    if (slow) await new Promise((resolve) => setTimeout(resolve, 800));
    await route.fulfill(answers(slow ? current : old)).catch(() => {});
  });
  await page.goto("/");
  await page.getByRole("button", { name: "Cari jawaban" }).click();
  await expect(page.getByText("Mencari pasal yang berlaku")).toBeVisible();
  await page.getByRole("button", { name: "Cari jawaban" }).click();
  await expect(page.getByRole("heading", { name: old?.text })).toBeVisible();
  await page.waitForTimeout(1000);
  await expect(page.getByRole("heading", { name: old?.text })).toBeVisible();
});

test("two dates are compared, and one can fail alone", async ({ page }) => {
  const asked = await reply(page, ({ date }) =>
    date === "2024-05-05" ? answers(old) : { status: 503, json: { detail: "Model sibuk." } },
  );
  await page.goto("/");
  await page.getByRole("link", { name: "Bandingkan", exact: true }).click();
  await expect(page).toHaveURL("/bandingkan");
  await expect(page.locator(".half")).toHaveCount(2);
  await page.getByLabel("Tanggal pertama").fill("2024-05-05");
  await page.getByRole("button", { name: "Bandingkan jawaban" }).click();
  await expect(page.getByText("Model sibuk.")).toBeVisible();
  await expect(page.getByRole("heading", { name: old?.text })).toBeVisible();
  expect(asked.map((body) => body.date).sort()).toEqual(["2024-05-05", "2026-12-26"]);
  await page.goBack();
  await expect(page).toHaveURL("/");
});

test("the text is shown when the page picture is missing", async ({ page }) => {
  await page.route("/pages/**", (route) => route.fulfill({ status: 404 }));
  await page.goto("/");
  await expect(page.locator("mark")).toContainText("5 (lima) tahun");
});

test("the evaluation shows every question, and opens with the keyboard", async ({ page }) => {
  await page.goto("/evaluasi");
  await expect(page.getByRole("heading", { level: 1 })).toContainText("22 dari 24 soal");
  await expect(page.locator("details")).toHaveCount(evaluation.questions.length);
  await expect(page.locator(".failures > li")).toHaveCount(3);
  const [first] = evaluation.questions;
  await page.locator("summary").first().focus();
  await page.keyboard.press("Enter");
  await expect(
    page
      .locator("details")
      .first()
      .getByText(first?.key ?? ""),
  ).toBeVisible();
  await page.locator(".dots i").first().hover();
  await expect(page.getByText(/detik: /)).toBeVisible();
});

test("every law in the collection links to its official PDF", async ({ page }) => {
  await page.goto("/");
  await page.getByRole("link", { name: "Tentang", exact: true }).click();
  await expect(page).toHaveURL("/tentang");
  const links = page.locator(".laws a");
  await expect(links).toHaveCount(6);
  for (const link of await links.all()) {
    await expect(link).toHaveAttribute("href", /^https:\/\/jdih\.kemnaker\.go\.id\/.+\.pdf$/);
  }
});

for (const width of [360, 768, 1440]) {
  test(`every state fits and is accessible at ${width}`, async ({ page }) => {
    const errors: string[] = [];
    page.on("pageerror", (error) => errors.push(error.message));
    page.on("console", (message) => {
      if (message.type() === "error" || /Content Security Policy/.test(message.text())) {
        errors.push(message.text());
      }
    });
    const text = `${"Jawaban yang sangat panjang tentang ketenagakerjaan. ".repeat(18)}${"x".repeat(90)}`;
    await page.setViewportSize({ width, height: 900 });
    await page.emulateMedia({ reducedMotion: "reduce" });
    await reply(page, () => answers({ ...old, text }));
    const check = async (state: string) => {
      const size = await page.evaluate(() => document.documentElement.scrollWidth);
      expect(size, state).toBe(width);
      const { violations } = await new AxeBuilder({ page }).analyze();
      expect(
        violations.map(({ id, nodes }) => [id, nodes[0]?.html]),
        state,
      ).toEqual([]);
    };
    await page.goto("/");
    await expect(page.locator(".mark").first()).toBeVisible();
    await check("answer");
    await page.getByRole("button", { name: "Teks pasal" }).click();
    await check("text");
    await page.getByRole("button", { name: holiday.label }).click();
    await check("refusal");
    await page.getByLabel("Pertanyaan").fill(`Boleh? ${"y".repeat(200)}`);
    await check("changed");
    await page.getByRole("button", { name: "Cari jawaban" }).click();
    await expect(page.locator(".answer")).toContainText("sangat panjang");
    await check("long answer");
    await page.goto("/bandingkan");
    await expect(page.locator(".mark").first()).toBeVisible();
    await check("compare");
    await page.goto("/evaluasi");
    await page.locator("summary").first().click();
    await check("evaluation");
    await page.goto("/tentang");
    await check("about");
    expect(errors).toEqual([]);
  });
}
