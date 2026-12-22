import { test } from "node:test";
import assert from "node:assert/strict";
import { chromium } from "playwright";
import { pathToFileURL } from "node:url";
test("Relève, scénarios et bornes calendaires hors ligne", async (t) => {
  const b = await chromium.launch({
    executablePath: process.env.ATLAS_CHROMIUM || undefined,
  });
  t.after(() => b.close());
  const p = await b.newPage({ offline: true });
  p.setDefaultTimeout(4000);
  const erreurs = [];
  p.on("pageerror", (e) => erreurs.push(e.message));
  await p.goto(pathToFileURL("site_frontiere/releve.html").href + "#TEL");
  assert.equal(await p.locator("details[open]").count(), 1);
  assert.equal(await p.innerText("#one"), "succès");
  assert.equal(await p.innerText("#two"), "échec");
  await p.getByText("Témoin en échec", { exact: true }).click();
  assert.equal(await p.innerText("#one"), "indéterminé");
  await p.getByText("Tout effacer", { exact: true }).click();
  assert.equal(await p.innerText("#two"), "indéterminé");
  for (let [key, n] of [
    ["Home", 184],
    ["End", 154],
  ]) {
    await p.locator("#jour").press(key);
    assert.equal(await p.innerText("#duree"), n + " jours");
  }
  assert.match(await p.innerText("#mois"), /30 avril 2025/);
  await p.locator("#jour").press("Home");
  for (let j = 1; j <= 31; j++) {
    if (j > 1) await p.locator("#jour").press("ArrowRight");
    const s = await p.innerText("#mois");
    assert.ok(s.includes(Math.min(j, 30) + " avril 2025"));
    assert.equal(s.includes("échéance atteinte"), j <= 3);
  }
  assert.equal(await p.locator("article").count(), 50);
  for (let width of [360, 1280]) {
    await p.setViewportSize({ width, height: 800 });
    for (let el of await p.locator("details").all()) {
      await el.evaluate((d) => (d.open = true));
      assert.ok(
        await p.evaluate(
          () => document.documentElement.scrollWidth <= innerWidth,
        ),
      );
    }
  }
  assert.deepEqual(erreurs, []);
});
