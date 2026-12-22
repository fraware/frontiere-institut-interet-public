import { test } from "node:test";
import assert from "node:assert/strict";
import { chromium } from "playwright";
import { pathToFileURL } from "node:url";
test("Le suivi reste lisible hors ligne sur téléphone et ordinateur", async (t) => {
  const b = await chromium.launch({
    executablePath: process.env.ATLAS_CHROMIUM || undefined,
  });
  t.after(() => b.close());
  const p = await b.newPage({ offline: true });
  p.setDefaultTimeout(4000);
  const errors = [];
  p.on("pageerror", (e) => errors.push(e.message));
  await p.goto(pathToFileURL("site_frontiere/suivi.html").href + "#LYO");
  assert.match(await p.innerText("#fiche"), /62 118/);
  await p.selectOption("#ville", "LYO");
  assert.match(await p.innerText("#water"), /-0,3/);
  await p.selectOption("#crit", "micro");
  assert.match(await p.innerText("#water"), /-0,2/);
  await p.locator("summary").click();
  const rows = p.locator("#cases button");
  assert.equal(await rows.count(), 50);
  for (let width of [360, 1280]) {
    await p.setViewportSize({ width, height: 800 });
    for (let r of await rows.all()) {
      const k = await r.textContent();
      await r.click();
      assert.ok((await p.innerText("#fiche")).startsWith(k));
      assert.equal(await p.locator("#fiche tr").count(), 5);
      assert.equal(
        await p.evaluate(
          () => document.documentElement.scrollWidth <= innerWidth,
        ),
        true,
        k,
      );
    }
  }
  await p.selectOption("#choix", "perte");
  assert.equal(await rows.count(), 3);
  assert.deepEqual(errors, []);
});
