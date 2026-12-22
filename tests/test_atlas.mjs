import test from "node:test";
import assert from "node:assert/strict";
import { chromium } from "playwright";
import { pathToFileURL } from "node:url";
import { readFile } from "node:fs/promises";

test("Atlas hors ligne, sélection partagée, seuils et export", async (t) => {
  const b = await chromium.launch({
    executablePath: process.env.ATLAS_CHROMIUM || undefined,
  });
  t.after(() => b.close());
  const p = await b.newPage({ offline: true });
  p.setDefaultTimeout(5000);
  const errors = [];
  p.on("pageerror", (e) => errors.push(e.message));
  p.on("console", (e) => {
    if (e.type() === "error") errors.push(e.text());
  });
  await p.goto(
    pathToFileURL(process.env.ATLAS_HTML || "site_frontiere/atlas.html").href,
  );
  await p.waitForSelector("#zone");
  assert.match(await p.innerText("#note"), /4\s047.*0 hors cadre.*720 non/);
  await p.click('#detail [data-key="75056"]');
  assert.equal(await p.locator("#detail .list a").count(), 799);
  await p.click('#detail [data-key="?"]');
  assert.equal(await p.locator("#detail .list a").count(), 720);
  await p.selectOption("#field", "2");
  await p.selectOption("#zone", "om");
  await p.fill("#query", "introuvable123");
  assert.match(await p.innerText("#detail"), /0 communes/);
  await p.click('[data-go="achats"]');
  await p.waitForSelector("#role");
  assert.match(await p.innerText("#detail"), /1 à 9 sur 27/);
  await p.click('[data-key="next"]');
  assert.match(await p.innerText("#detail"), /10 à 18/);
  await p.click('[data-key="hop"]');
  assert.equal(await p.inputValue("#role"), "1");
  await p.selectOption("#type", "liens");
  await p.waitForSelector("text=Hiérarchie administrative", {
    state: "attached",
  });
  await p.waitForFunction(() =>
    document.querySelector("#detail h2")?.innerText.includes("informatique"),
  );
  await p.fill("#query", "informatique");
  await p.click('button[data-key^="new"]');
  await p.click('[data-go="delais"]');
  await p.waitForSelector("#seuil");
  assert.match(await p.innerText("#detail"), /178,5 j → 183,5 j/);
  assert.equal(await p.innerText(".num"), "0 sur 64");
  await p.click('#legend [data-key="@180"]');
  assert.equal(await p.innerText(".num"), "6 sur 64");
  assert.match(await p.textContent("#chart"), /36 \/ 64.*30 \/ 64/);
  await p.reload();
  await p.waitForSelector(".num");
  assert.equal(await p.innerText(".num"), "6 sur 64");
  const [download] = await Promise.all([
    p.waitForEvent("download"),
    p.click("#image"),
  ]);
  const image = await readFile(await download.path());
  assert.equal(image.readUInt32BE(16), 1680);
  assert.ok(image.length > 30000);
  await p.selectOption("#which", "premier");
  await p.selectOption("#org", "CRE");
  assert.match(await p.innerText("#detail"), /Aucun résultat/);
  await p.click('nav [data-go="temps"]');
  await p.waitForSelector("#nature");
  assert.equal(await p.innerText(".num"), "32,3 %");
  const reference = (await readFile("atlas/ordres.csv", "utf8"))
    .trim()
    .split("\n");
  for (const nature of ["TOUS", "ARRETE", "DECRET"]) {
    await p.selectOption("#nature", nature);
    const [file] = await Promise.all([
      p.waitForEvent("download"),
      p.click("#dataCSV"),
    ]);
    const actual = (await readFile(await file.path(), "utf8"))
      .trim()
      .split("\n");
    assert.deepEqual(
      actual,
      reference.filter((v, i) => !i || v.startsWith(nature + ",")),
    );
  }
  await p.selectOption("#nature", "TOUS");
  await p.selectOption("#ties", "oui");
  assert.equal(await p.innerText(".num"), "27,8 %");
  await p.click('#chart [data-key="g5"]');
  assert.equal(await p.innerText(".num"), "36,9 %");
  await p.click('[data-go="poids"]');
  await p.waitForSelector("#retraits");
  await p.reload();
  await p.waitForSelector("#retraits");
  assert.match(await p.innerText("#detail"), /24 baisses sur 24/);
  assert.equal(await p.innerText(".num"), "-3,4 pts");
  await p.click('#chart [data-key="p2"]');
  assert.equal(
    await p.locator("#retraits button[aria-pressed=true]").count(),
    1,
  );
  await p.click('nav [data-go="preuves"]');
  await p.waitForSelector("#entry");
  const ids = await p
    .locator("#chart [data-key]")
    .evaluateAll((nodes) => nodes.map((el) => el.dataset.key));
  assert.equal(new Set(ids).size, 45);
  for (const id of ids) {
    await p.locator('#chart [data-key="' + id + '"]').dispatchEvent("click");
    assert.equal(await p.inputValue("#entry"), id);
    assert.ok((await p.innerText("#detail")).includes(id));
    assert.match(
      await p.locator("#detail a").first().getAttribute("href"),
      /^https:/,
    );
  }
  await p.selectOption("#filterProof", "fragile");
  assert.match(await p.innerText("#legend"), /6 sur 45/);
  await p.selectOption("#filterProof", "partage");
  assert.match(await p.innerText("#legend"), /26 sur 45/);
  await p.selectOption("#caseId", "S011");
  await p.selectOption("#filterProof", "retrait");
  assert.match(await p.innerText("#legend"), /4 sur 45/);
  await p.reload();
  await p.waitForSelector("#entry");
  assert.equal(await p.inputValue("#filterProof"), "retrait");
  assert.equal(await p.inputValue("#entry"), "S011-E01");
  const [note] = await Promise.all([
    p.waitForEvent("download"),
    p.click("#review"),
  ]);
  assert.match(await readFile(await note.path(), "utf8"), /S011-E01/);
  await p.click('nav [data-go="capacites"]');
  await p.waitForSelector("#task");
  for (const [level, count] of [9, 6, 5, 3].entries()) {
    await p.selectOption("#rule", String(level));
    assert.ok(
      (await p.innerText("#legend")).startsWith(count + " tâches sur 9"),
    );
  }
  const observationIds = await p
    .locator("#chart [data-key]")
    .evaluateAll((nodes) =>
      nodes
        .map((n) => n.dataset.key)
        .filter((k) => /^[A-Z]{3}[0-9]{2}$/.test(k)),
    );
  assert.equal(new Set(observationIds).size, 31);
  for (const id of observationIds) {
    await p.dispatchEvent('#chart [data-key="' + id + '"]', "click");
    assert.ok((await p.innerText("#detail")).includes(id));
  }
  await p.selectOption("#rule", "1");
  await p.selectOption("#task", "TEL");
  await p.selectOption("#omit", "P01");
  await p.reload();
  await p.waitForSelector("#task");
  assert.match(await p.innerText("#legend"), /3 tâches sur 9.*P01/);
  assert.match(await p.innerText("#detail"), /TEL01/);
  await p.setViewportSize({ width: 390, height: 844 });
  for (const v of [
    "carte",
    "achats",
    "liens",
    "delais",
    "temps",
    "preuves",
    "capacites",
  ]) {
    await p.evaluate((v) => (location.hash = "vue=" + v), v);
    await p.waitForSelector(
      {
        carte: "#field",
        achats: "#role",
        liens: "#role",
        delais: "#org",
        temps: "#distance",
        preuves: "#entry",
        capacites: "#task",
      }[v],
    );
    await p.waitForFunction(
      (v) =>
        new URLSearchParams(location.hash.slice(1)).get("vue") === v &&
        document.querySelector("#chart svg") &&
        (!["liens", "achats"].includes(v) ||
          document.querySelector("#type")?.value === v),
      v,
    );
    for (let i = 0; i < 2; i++) {
      await p.click("#zoom");
      assert.ok(
        await p.evaluate(
          () => document.documentElement.scrollWidth <= innerWidth,
        ),
        v,
      );
    }
  }
  assert.deepEqual(errors, []);
});
