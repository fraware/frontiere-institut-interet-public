import { test } from "node:test";
import assert from "node:assert/strict";
import { chromium } from "playwright";
import { pathToFileURL } from "node:url";
test("Les 50 trajectoires restent consultables hors ligne", async (t) => {
  const b = await chromium.launch({
    executablePath: process.env.ATLAS_CHROMIUM || undefined,
  });
  t.after(() => b.close());
  const p = await b.newPage({ offline: true });
  const errors = [];
  p.on("pageerror", (e) => errors.push(e.message));
  p.setDefaultTimeout(5000);
  await p.goto(pathToFileURL("site_frontiere/trajectoires.html").href);
  const rows = p.locator("#lignes button");
  assert.equal(await rows.count(), 50);
  let total = 0;
  for (const row of await rows.all()) {
    const id = await row.getAttribute("id");
    await row.click();
    assert.ok((await p.innerText("#nom")).startsWith(id + " · "));
    const n = await p.locator("#fiche section").count();
    total += n;
    assert.ok(n >= 2);
    assert.equal(
      await p.locator('#fiche section:has(a[href^="https://"])').count(),
      n,
    );
  }
  assert.equal(total, 145);
  for (const [i, n] of [50, 34, 13, 8].entries()) {
    await p.locator("#seuils button").nth(i).click();
    assert.equal(await rows.count(), n);
  }
  await p.selectOption("#episode", "perte");
  assert.equal(await rows.count(), 0);
  assert.ok(await p.isHidden("#dossier"));
  await p.click("#raz");
  await p.selectOption("#indice", "personne");
  await p.selectOption("#episode", "perte");
  assert.equal(await rows.count(), 2);
  await p.fill("#q", "Sarthe");
  await p.reload();
  assert.equal(await rows.count(), 1);
  assert.match(await p.innerText("#fiche"), /SOC03/);
  await p.setViewportSize({ width: 390, height: 840 });
  await p.click("#raz");
  await p.click("#MAS");
  assert.equal(
    await p.evaluate(() => document.documentElement.scrollWidth),
    390,
  );
  assert.match(await p.innerText("#fiche"), /MAS03/);
  assert.deepEqual(errors, []);
});
