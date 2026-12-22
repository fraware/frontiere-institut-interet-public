"use strict";
(() => {
  const $ = (id) => document.getElementById(id);
  const green = "#161616",
    ink = "#282828",
    rust = "#767676",
    muted = "#676767",
    light = "#d2d2d2",
    paper = "#ffffff";
  const git =
    "https://github.com/fraware/frontiere-interet-public/blob/9b3d3aee0a2ffb24b189a672243bc0ffa4b68498/";
  const fmt = (n) => n.toLocaleString("fr-FR", { maximumFractionDigits: 1 });
  const esc = (s) =>
    String(s).replace(
      /[&<>"']/g,
      (c) =>
        ({
          "&": "&amp;",
          "<": "&lt;",
          ">": "&gt;",
          '"': "&quot;",
          "'": "&#39;",
        })[c],
    );
  const fold = (s) =>
    s.normalize("NFD").replace(/\p{M}/gu, "").toLowerCase().replace(/œ/g, "oe");
  const short = (s, n) => (s.length > n ? s.slice(0, n - 1) + "…" : s);
  const link = (href, x) =>
    '<a target="_blank" rel="noopener noreferrer" href="' +
    esc(href) +
    '">' +
    esc(x) +
    " ↗</a>";
  const txt = (x, y, s, size = 16, c = ink, anchor = "start", w = 400) =>
    '<text x="' +
    x +
    '" y="' +
    y +
    '" font-size="' +
    size +
    '" fill="' +
    c +
    '" text-anchor="' +
    anchor +
    '" font-weight="' +
    w +
    '">' +
    esc(s) +
    "</text>";
  const circle = (x, y, r, c, extra = "") =>
    '<circle cx="' +
    x +
    '" cy="' +
    y +
    '" r="' +
    r +
    '" fill="' +
    c +
    '" ' +
    extra +
    "/>";
  const path = (d, c, w = 1, extra = "") =>
    '<path d="' +
    d +
    '" stroke="' +
    c +
    '" stroke-width="' +
    w +
    '" fill="none" ' +
    extra +
    "/>";
  const key = (id, label) =>
    'data-key="' + esc(id) + '" data-label="' + esc(label) + '"';
  const item = (id, label, num, active = false) =>
    '<button class="item" data-key="' +
    esc(id) +
    '" aria-pressed="' +
    active +
    '"><span>' +
    esc(label) +
    "</span><span>" +
    esc(num) +
    "</span></button>";
  const row = (s, a) =>
    '<div class="row"><h3>' + esc(s) + "</h3>" + a + "</div>";
  const opt = (id, title, choices, def, wide = false) =>
    '<label class="' +
    (wide ? "grow" : "") +
    '">' +
    title +
    '<select id="' +
    id +
    '">' +
    choices
      .map(
        ([v, t]) =>
          '<option value="' +
          esc(v) +
          '" ' +
          (String(v) === String(def) ? "selected" : "") +
          ">" +
          esc(t) +
          "</option>",
      )
      .join("") +
    "</select></label>";
  const search = (val, placeholder) =>
    '<label class="grow">Rechercher<input id="query" type="search" maxlength="100" placeholder="' +
    esc(placeholder) +
    '" value="' +
    esc(val) +
    '"></label>';
  const series = (rows, k) => {
    const a = new Map();
    for (const r of rows) {
      const id = r[k];
      if (!a.has(id)) a.set(id, []);
      a.get(id).push(r);
    }
    return a;
  };
  const cache = {};
  async function load(id) {
    if (!cache[id])
      cache[id] = (async () => {
        const bytes = Uint8Array.from(atob(window.atlasData[id]), (c) =>
          c.charCodeAt(0),
        );
        const s = new Blob([bytes])
          .stream()
          .pipeThrough(new DecompressionStream("gzip"));
        return new Response(s).json();
      })();
    return cache[id];
  }
  let view,
    params,
    select,
    caption,
    stamp = 0;
  const val = (k, def = "") => params.get(k) ?? def;
  function state(changes) {
    for (const [k, v] of Object.entries(changes))
      if (v == null || v === "") params.delete(k);
      else params.set(k, v);
    try {
      history.replaceState(null, "", "#" + params);
    } catch {
      /* Le fichier reste utilisable dans une vue isolée. */
    }
    $("message").textContent = "";
  }
  function chart(body, h, desc, foot) {
    caption = desc;
    $("chart").innerHTML =
      '<svg role="img" aria-label="' +
      esc(desc) +
      '" xmlns="http://www.w3.org/2000/svg" font-family="Arial,sans-serif" viewBox="0 0 760 ' +
      h +
      '"><title>' +
      esc(desc) +
      "</title>" +
      body +
      "</svg>";
    $("note").textContent = foot;
    $("hover").hidden = true;
  }
  function header(title, tag, intro, method) {
    $("title").textContent = title;
    $("tag").textContent = tag;
    $("intro").textContent = intro;
    $("method").innerHTML = method;
    document.title = title + " · Frontière";
  }
  function mapView(d) {
    const { points, rows, fields, fond } = d;
    header(
      "Où la recherche est-elle implantée ?",
      "01   /   Répertoire national des structures de recherche",
      "Choisissez une discipline, puis une commune. Les disques situent les structures de recherche à partir de leur adresse déclarée. Une discipline publiée ne garantit ni expertise opérationnelle ni disponibilité.",
      "<p>Registre du 8 octobre 2026. Une structure compte une fois par sélection. Plusieurs disciplines peuvent figurer sur une même fiche. Seule la classification « domaine scientifique » est utilisée. Le filtre textuel porte sur les noms, sigles, identifiants, communes et codes postaux.</p><p>Le point est celui de la mairie de la commune, pas du laboratoire. Le fond représente les mairies géolocalisées de l’Annuaire, en projection équirectangulaire corrigée au parallèle central. Les cinq encarts ultramarins ont des échelles distinctes. Les codes ambigus, les adresses manquantes et les territoires hors champ restent dans la liste.</p><p>" +
        link(git + "institutionnel/entites/rnsr", "Registre de la recherche") +
        " · " +
        link(
          git.replace("9b3d3aee0a2ffb24b189a672243bc0ffa4b68498", "main") +
            "scripts/atlas.py",
          "Appariement et sources",
        ) +
        "</p>",
    );
    $("tools").innerHTML =
      opt(
        "field",
        "Discipline",
        [
          ["", "Tous les domaines"],
          ...fields.map((f, i) => [i, f]),
          ["x", "Domaine absent"],
        ],
        val("f"),
        true,
      ) +
      search(val("q"), "Structure, ville ou identifiant") +
      opt(
        "zone",
        "Cadrage",
        [
          ["", "France"],
          ["idf", "Île-de-France"],
          ["om", "Outre-mer"],
        ],
        val("z"),
      );
    const names = rows.map((r) => fold(r.slice(0, 6).join(" ")));
    const boxes = {
      FR: [-5.5, 10, 41, 51.35],
      971: [-61.85, -61, 15.78, 16.58],
      972: [-61.27, -60.79, 14.38, 14.92],
      973: [-55, -51.5, 2.9, 5.9],
      974: [55.12, 55.88, -21.45, -20.84],
      976: [45, 45.33, -13.02, -12.58],
    };
    const noms = [
      "Guadeloupe",
      "Martinique",
      "Guyane",
      "La Réunion",
      "Mayotte",
    ];
    let oldZone, positions, back;
    function projection(z) {
      const frames = {},
        bounds = z === "idf" ? [1.4, 3.6, 48.1, 49.3] : boxes.FR;
      if (z !== "om") frames.FR = [bounds, 20, 5, 720, z ? 590 : 473];
      back = "";
      if (z !== "idf")
        for (const [i, k] of ["971", "972", "973", "974", "976"].entries()) {
          const x = z ? (i % 3) * 252 + 4 : i * 152 + 2,
            y = z ? Math.floor(i / 3) * 290 + 35 : 493,
            w = z ? 244 : 148,
            h = z ? 219 : 91;
          frames[k] = [boxes[k], x, y, w, h];
          back += txt(
            x + w / 2,
            y + h + 20,
            noms[i],
            z ? 19 : 15,
            muted,
            "middle",
          );
        }
      positions = {};
      for (const [k, [[a, b, c, e], x, y, w, h]] of Object.entries(frames)) {
        const t = Math.cos(((c + e) * Math.PI) / 360),
          s = Math.min(w / ((b - a) * t), h / (e - c));
        function xy([u, v]) {
          return u < a || u > b || v < c || v > e
            ? null
            : [
                Math.round(x + w / 2 + (u - (a + b) / 2) * s * t),
                Math.round(y + h / 2 - (v - (c + e) / 2) * s),
              ];
        }
        const coords = new Set();
        for (const p of fond[k]) {
          const v = xy(p);
          if (v) coords.add(v.join(" "));
        }
        back += path(
          [...coords].map((v) => "M" + v + "h.3").join(""),
          "#c1c1c1",
          k === "FR" && !z ? 1.5 : 3,
          'stroke-linecap="round"',
        );
        for (const [id, [, u, v]] of Object.entries(points)) {
          if ((id.startsWith("97") ? id.slice(0, 3) : "FR") === k) {
            const pos = xy([u, v]);
            if (pos) positions[id] = pos;
          }
        }
      }
      oldZone = z;
    }
    function draw() {
      const f = $("field").value,
        q = $("query").value,
        z = $("zone").value;
      state({ q, f, z });
      if (oldZone !== z) projection(z);
      const needle = fold(q.trim());
      const hits = rows.filter(
        (r, i) =>
          (!f || (f === "x" ? !r[6].length : r[6].includes(+f))) &&
          names[i].includes(needle),
      );
      const g = series(hits, 3),
        missing = g.get("") || [];
      g.delete("");
      const cities = [...g.keys()]
        .filter((k) => positions[k])
        .sort(
          (a, b) => g.get(b).length - g.get(a).length || a.localeCompare(b),
        );
      const shown = cities.reduce((n, k) => n + g.get(k).length, 0);
      let sel = val("ville");
      if (sel !== "?" && !cities.includes(sel)) sel = "";
      const layers = [],
        labels = [],
        occupied = [];
      for (const id of cities) {
        const [x, y] = positions[id],
          n = g.get(id).length,
          name = points[id][0];
        const r = Math.sqrt(n) * 1.12 * (z ? 1.55 : 1);
        const desc = name + " · " + fmt(n);
        layers.push(
          "<g " +
            key(id, desc) +
            ">" +
            circle(x, y, Math.max(7, r), "transparent") +
            circle(
              x,
              y,
              r,
              sel === id ? rust : green,
              'fill-opacity=".75" stroke="#fff" stroke-width=".55"',
            ) +
            (id === sel
              ? circle(
                  x,
                  y,
                  r + 4,
                  "none",
                  'stroke="' + rust + '" stroke-width="2"',
                )
              : "") +
            "</g>",
        );
        if (
          y < 485 &&
          (!z || z === "idf") &&
          (labels.length < 9 || sel === id)
        ) {
          const left = x > 510,
            xx = x + (left ? -1 : 1) * (r + 6),
            wid = name.length * 9 + 10;
          const rect = [
            xx - (left ? wid : 0),
            y - 13,
            xx + (left ? 0 : wid),
            y + 11,
          ];
          if (
            rect[0] > 2 &&
            rect[2] < 758 &&
            y > 16 &&
            !occupied.some(
              ([a, b, c, e]) =>
                rect[0] < c && rect[2] > a && rect[1] < e && rect[3] > b,
            )
          ) {
            occupied.push(rect);
            labels.push(
              '<g pointer-events="none" stroke="' +
                paper +
                '" stroke-width="4" paint-order="stroke">' +
                txt(xx, y + 5, name, 17, ink, left ? "end" : "start", 600) +
                "</g>",
            );
          }
        }
      }
      $("legend").textContent =
        "Aire proportionnelle au nombre de structures · Fond gris ponctué par les mairies";
      chart(
        back + layers.reverse().join("") + labels.join(""),
        620,
        $("field").selectedOptions[0].text +
          (q ? " · " + short(q, 26) : "") +
          " · " +
          fmt(shown) +
          " sur " +
          fmt(hits.length) +
          " dans le cadre · " +
          missing.length +
          " non localisées" +
          (sel && sel !== "?"
            ? " · " + points[sel][0] + " (" + g.get(sel).length + ")"
            : ""),
        fmt(shown) +
          " structures dans le cadre · " +
          fmt(hits.length - missing.length - shown) +
          " hors cadre · " +
          fmt(missing.length) +
          " non localisées. Les territoires ultramarins sont à des échelles distinctes.",
      );
      const list = sel === "?" ? missing : g.get(sel);
      $("detail").innerHTML =
        '<div class="eyebrow">' +
        fmt(hits.length) +
        " structures sélectionnées</div><h2>" +
        (sel === "?"
          ? "Localisation indéterminée"
          : sel
            ? esc(points[sel][0])
            : cities.length + " communes dans le cadre") +
        "</h2>" +
        (sel
          ? '<button class="tinybtn" data-key="">← Toutes les communes</button>'
          : '<p class="muted">Sélectionnez un disque ou un nom pour ouvrir les fiches du registre.</p>') +
        (sel !== "?"
          ? item("?", "Examiner les fiches non localisées", missing.length)
          : "") +
        (list
          ? "<h3>" +
            fmt(list.length) +
            ' fiches</h3><div class="list">' +
            list
              .map(
                (r) =>
                  '<div class="item"><div>' +
                  link(
                    git +
                      "institutionnel/entites/rnsr/" +
                      r[7] +
                      ".jsonl#L" +
                      r[8],
                    r[1],
                  ) +
                  "<br><small>" +
                  esc([r[2], r[0], r[4], r[5]].filter(Boolean).join(" · ")) +
                  "</small><br><small>" +
                  esc(
                    r[6].map((i) => fields[i]).join(" · ") || "Domaine absent",
                  ) +
                  "</small>" +
                  (sel === "?"
                    ? '<br><small class="rust">' +
                      (!r[4]
                        ? "Commune absente"
                        : !/^\d{5}$/.test(r[5])
                          ? "Code postal absent ou hors format"
                          : "Aucune correspondance unique dans le périmètre") +
                      "</small>"
                    : "") +
                  "</div></div>",
              )
              .join("") +
            "</div>"
          : '<div class="list">' +
            cities
              .map((k) => item(k, points[k][0] + " · " + k, g.get(k).length))
              .join("") +
            "</div>") +
        '<h3>Explorer une autre échelle</h3><div class="actions"><button data-key="@idf">Île-de-France</button><button data-key="@om">Outre-mer</button><button data-key="@">France</button></div>';
    }
    select = (k) => {
      if (k.startsWith("@")) {
        $("zone").value = k.slice(1);
        state({ ville: null });
      } else state({ ville: k });
      draw();
    };
    $("tools").oninput = () => {
      state({ ville: null });
      draw();
    };
    draw();
  }
  const measure = document.createElement("canvas").getContext("2d");
  function wrapped(label, x, y, width, limit, color) {
    measure.font = "bold 15px Arial";
    const lines = [];
    let line = "";
    for (const word of label.split(" ")) {
      const candidate = line ? line + " " + word : word;
      if (line && measure.measureText(candidate).width > width) {
        lines.push(line);
        line = word;
      } else line = candidate;
    }
    if (line) lines.push(line);
    const count = Math.min(limit, lines.length);
    return lines
      .slice(0, count)
      .map((l, i) => {
        let shown = l + (i === count - 1 && lines.length > limit ? "…" : "");
        while (shown.length > 1 && measure.measureText(shown).width > width)
          shown = shown.slice(0, -2) + "…";
        return txt(
          x,
          y + 5 + (i - (count - 1) / 2) * 17,
          shown,
          15,
          color,
          "start",
          700,
        );
      })
      .join("");
  }
  function graphView(data, achats) {
    const names = data.ids
      ? Object.fromEntries(data.ids.map((k, i) => [k, data.labels[i]]))
      : data.labels;
    const edges = data.ids
      ? data.arcs.map(([a, b, ...rest]) => [data.ids[a], data.ids[b], ...rest])
      : data.arcs;
    const dirs = achats
      ? ["Acheteur", "Fournisseur"]
      : ["Service rattaché", "Service de tutelle"];
    const index = [0, 1].map((n) => {
      const m = series(edges, n);
      for (const [k, v] of m) m.set(k, series(v, 1 - n));
      return m;
    });
    const nb = [...index[0].values()].reduce((s, m) => s + m.size, 0);
    const start = achats
      ? "130018351"
      : "FRONTIERE-INST-DILA-1774A61B-42E1-4272-B6BB-7BA4CC44B8AC";
    header(
      achats
        ? "Qui achète auprès de qui ?"
        : "À qui ce service est-il rattaché ?",
      "02   /   " +
        (achats
          ? "Attributions de marchés · 1ᵉʳ sept. au 19 déc. 2026"
          : "Organisation administrative · Octobre 2026"),
      achats
        ? "Suivez les liens entre acheteurs et fournisseurs. Sélectionnez un fournisseur pour retrouver les autres acheteurs qui le citent."
        : "Parcourez les rattachements directs dans les deux sens. Sélectionnez un service pour lire la relation déclarée et poursuivre le parcours.",
      achats
        ? "<p>Sur " +
            fmt(data.audit.lignes) +
            " lignes archivées, " +
            fmt(data.audit.attribue) +
            " portent la décision « attribué ». Les " +
            fmt(edges.length) +
            " lignes retenues donnent " +
            fmt(nb) +
            " paires distinctes. Les deux SIREN doivent être uniques dans leurs cellules, distincts, reconnus par la source et associés à un nom et à une catégorie juridique retenue. Les groupements à identifiants multiples sont écartés. La couverture est partielle.</p><p>Un lien représente une cooccurrence dans un avis d’attribution. Plusieurs lots ou versions peuvent concerner une même paire. Le nombre d’avis distincts mesure la fréquence de citation dans cet extrait. Il laisse ouverts les montants exécutés, la substituabilité et le degré de dépendance. " +
            link(
              git + "institutionnel/marches_attribues/manifest.json",
              "Inventaire des sources",
            ) +
            "</p>"
        : "<p>Les " +
            fmt(edges.length) +
            " mentions DEPEND_DE des deux annuaires de la DILA décrivent " +
            fmt(nb) +
            " relations orientées distinctes. Les rattachements multiples sont conservés. Une relation administrative ne démontre ni transfert de fonds ni collaboration. Les liens ne sont pas joints aux attributions sur la base de noms similaires.</p><p>" +
            link(git + "institutionnel/relations", "Relations publiées") +
            "</p>",
    );
    const initial = val("id", start);
    let role = val("sens", achats ? "0" : "1") === "1" ? 1 : 0;
    let focus = index[role].has(initial) ? initial : [...index[role].keys()][0];
    let chosen = val("lien"),
      page = Number(val("page")) || 0;
    $("tools").innerHTML =
      opt(
        "type",
        "Registre",
        [
          ["achats", "Avis d’attribution"],
          ["liens", "Hiérarchie administrative"],
        ],
        achats ? "achats" : "liens",
      ) +
      opt(
        "role",
        "Point de départ",
        dirs.map((v, i) => [i, v]),
        role,
      ) +
      search("", "Nom ou identifiant");
    const name = (k) => names[k];
    function draw() {
      const m = index[role].get(focus),
        rev = index[1 - role];
      const count = (k) =>
        achats ? new Set(m.get(k).map((e) => e[4])).size : m.get(k).length;
      const keys = [...m.keys()].sort(
        (a, b) =>
          rev.get(b).size - rev.get(a).size ||
          name(a).localeCompare(name(b), "fr"),
      );
      const limit = 9;
      page = Math.max(
        0,
        Math.min(Math.floor((keys.length - 1) / limit), Math.trunc(page)),
      );
      const visible = keys.slice(page * limit, (page + 1) * limit);
      if (!visible.includes(chosen)) chosen = visible[0];
      const others = [...rev.get(chosen).keys()]
        .filter((k) => k !== focus)
        .sort((a, b) => name(a).localeCompare(name(b), "fr"));
      state({ id: focus, sens: role, lien: chosen, page: page || null });
      const q = fold($("query").value.trim());
      document.querySelector(".grid").classList.toggle("searching", !!q);
      let svg =
        txt(10, 32, dirs[role], 16, green, "start", 700) +
        txt(
          285,
          32,
          dirs[1 - role] + " · " + keys.length,
          16,
          green,
          "start",
          700,
        ) +
        txt(
          560,
          32,
          role
            ? achats
              ? "Autres fournisseurs"
              : "Autres tutelles"
            : achats
              ? "Autres acheteurs"
              : "Autres services",
          16,
          rust,
          "start",
          700,
        );
      const pos = (i, n) =>
        n === 1 ? 283 : 283 + (i - (n - 1) / 2) * Math.min(89, 420 / (n - 1));
      const cy = pos(visible.indexOf(chosen), visible.length);
      for (const [j, k] of others.slice(0, 9).entries()) {
        const y = pos(j, Math.min(9, others.length));
        svg += path(
          "M476 " + cy + " C515 " + cy + " 512 " + y + " 548 " + y,
          rust,
          1.8,
        );
        svg +=
          "<g " +
          key("alt" + k, name(k)) +
          ">" +
          circle(548, y, 5, rust) +
          wrapped(name(k), 561, y, 190, 2, ink) +
          '<rect x="535" y="' +
          (y - 20) +
          '" width="220" height="40" fill="transparent"/></g>';
      }
      if (!others.length) svg += txt(565, 285, "Aucun autre lien", 16, muted);
      if (others.length > 9)
        svg += txt(
          552,
          541,
          "+ " + (others.length - 9) + " dans la liste",
          15,
          rust,
        );
      for (const [j, k] of visible.entries()) {
        const y = pos(j, visible.length),
          active = k === chosen;
        svg += path(
          "M164 283 C225 283 203 " + y + " 268 " + y,
          active ? green : "#b5b5b5",
          active ? 3 : 1.6,
        );
        svg +=
          "<g " +
          key("via" + k, name(k)) +
          '><rect x="268" y="' +
          (y - 21) +
          '" width="208" height="42" rx="4" fill="' +
          (active ? green : "#e8e8e8") +
          '"/>' +
          wrapped(
            name(k).replace(/^Centre de recherche INRIA - /, "INRIA · "),
            278,
            y,
            189,
            2,
            active ? "white" : ink,
          ) +
          "</g>";
      }
      svg +=
        circle(164, 283, 7, green) +
        wrapped(name(focus), 8, 283, 138, 7, green);
      $("legend").textContent =
        fmt(nb) +
        " liens distincts · " +
        fmt(Object.keys(names).length) +
        " entités · Trait = relation directe";
      chart(
        svg,
        565,
        short(name(focus), 47) +
          " · " +
          keys.length +
          " liens directs · " +
          short(name(chosen), 42),
        "De gauche à droite, le point de départ, ses voisins directs et les autres entités liées au voisin sélectionné. Le trait épais indique votre sélection. Aucun montant ni degré de dépendance ne se déduit de ces liens.",
      );
      let result =
        '<div class="eyebrow">' +
        dirs[role] +
        "</div><h2>" +
        esc(name(focus)) +
        "</h2>";
      if (q) {
        const finds = [...index[role].keys()]
          .filter((k) => fold(names[k] + " " + k).includes(q))
          .sort((a, b) => index[role].get(b).size - index[role].get(a).size);
        result =
          "<h3>" +
          fmt(finds.length) +
          ' résultats · liens directs</h3><div class="list">' +
          finds
            .slice(0, 150)
            .map((k) =>
              item(
                "new" + k,
                name(k) + " · " + k.slice(-9),
                index[role].get(k).size,
              ),
            )
            .join("") +
          "</div><small>" +
          (finds.length > 150
            ? "150 premiers résultats. Précisez le nom."
            : "") +
          "</small>" +
          item("end", "Fermer la recherche", "×");
      } else {
        const refs = m.get(chosen);
        result +=
          "<small>" +
          esc(focus) +
          "</small>" +
          row(
            "Liens " +
              (page * limit + 1) +
              " à " +
              (page * limit + visible.length) +
              " sur " +
              keys.length,
            keys.length > limit
              ? '<div><button class="tinybtn" data-key="prev" aria-label="Précédents">←</button> <button class="tinybtn" data-key="next" aria-label="Suivants">→</button></div>'
              : "",
          );
        result +=
          '<div class="callout"><strong>' +
          esc(name(chosen)) +
          "</strong><br><small>" +
          esc(chosen) +
          "</small><p>" +
          (achats ? "Avis distincts · " : "Mentions · ") +
          count(chosen) +
          "<br>Autres liens · " +
          others.length +
          '</p></div><button data-key="hop">Poursuivre depuis cette entité →</button><details open><summary>Pièces de cette relation (' +
          refs.length +
          ')</summary><div class="list">';
        for (const e of refs) {
          const href =
            git +
            "institutionnel/" +
            (achats
              ? "marches_attribues/quotidiens/" + e[2] + ".csv"
              : "relations/" + e[2] + ".jsonl") +
            "#L" +
            e[3];
          result +=
            '<div class="item">' +
            link(
              href,
              achats
                ? e[4] + " · " + (e[5] || "lot non précisé") + " · " + e[2]
                : "DILA · " + e[2] + " · ligne " + e[3],
            ) +
            "</div>";
        }
        result +=
          '</div></details><h3>Voisins directs · autres liens par voisin</h3><div class="list">' +
          visible
            .map((k) =>
              item("via" + k, name(k), rev.get(k).size - 1, k === chosen),
            )
            .join("") +
          "</div>";
        if (others.length)
          result +=
            '<h3>Autres liens de la sélection</h3><div class="list">' +
            others.map((k) => item("alt" + k, name(k), "→")).join("") +
            "</div>";
      }
      $("detail").innerHTML = result;
    }
    function move(id, r) {
      role = r;
      focus = id;
      page = 0;
      chosen = "";
      $("role").value = r;
      $("query").value = "";
      draw();
    }
    select = (k) => {
      if (k === "hop") return move(chosen, 1 - role);
      if (k.startsWith("new") || k.startsWith("alt"))
        return move(k.slice(3), role);
      if (k === "next") page++;
      if (k === "prev") page--;
      if (k.startsWith("via")) chosen = k.slice(3);
      $("query").value = "";
      draw();
    };
    $("tools").oninput = (e) => {
      if (e.target.id === "type") return go(e.target.value);
      if (e.target.id === "role") return move(chosen, 1 - role);
      draw();
    };
    draw();
  }
  function delayView(rows) {
    header(
      "Un même avis, deux calendriers",
      "03   /   Journal officiel · 16 novembre au 13 décembre 2026",
      "Déplacez le seuil pour comparer le délai jusqu’à l’acte et le délai jusqu’à sa publication. Chaque signe représente un couple acte-organisme. Le seuil du protocole est de 30 jours.",
      "<p>Les 24 numéros étudiés contiennent 1 536 décrets et arrêtés. 91 actes citent un avis repéré de l’un des six organismes, un décret en cite deux. Les visas sont extraits automatiquement et attendent une relecture indépendante. Une citation laisse la date du premier usage inconnue.</p><p>Le délai est calculé en jours calendaires depuis le dernier avis cité ou, en analyse de sensibilité, le premier. Une clause sans date exclut tout le couple du calcul ponctuel. Pour les bornes des effectifs, chaque date manquante varie indépendamment jusqu’au jour de l’acte. Le dernier avis se situe au plus tôt au dernier avis connu. Le premier se situe au plus tard au premier avis connu. En l’absence de date connue, l’ancienneté est indéterminée. La date de publication ajoute le décalage connu. Les deux extrêmes sont des bornes logiques, distinctes d’un intervalle de confiance.</p><p>" +
        link(git + "donnees/jorf/PROTOCOLE.md", "Plan initial") +
        " · " +
        link(git + "donnees/jorf/citations.csv", "Citations") +
        " · " +
        link(git + "docs/DELAIS_AVIS_JORF.md", "Article et démonstration") +
        "</p>",
    );
    const h = Math.min(365, Math.max(0, Math.floor(Number(val("h", 30)) || 0)));
    $("tools").innerHTML =
      opt(
        "org",
        "Organisme",
        [
          ["", "Tous"],
          ...["HAS", "CNEN", "CNIL", "ANSES", "ARCEP", "CRE"].map((x) => [
            x,
            x,
          ]),
        ],
        val("org"),
      ) +
      opt(
        "which",
        "Avis de référence",
        [
          ["dernier", "Dernier avis"],
          ["premier", "Premier avis"],
        ],
        val("a"),
      ) +
      opt(
        "week",
        "Publication",
        [
          ["", "Quatre semaines"],
          ["0", "16 – 22 nov."],
          ["1", "23 – 29 nov."],
          ["2", "30 nov. – 6 déc."],
          ["3", "7 – 13 déc."],
        ],
        val("w"),
      ) +
      '<label class="grow"><span id="days"></span><input id="seuil" type="range" min="0" max="365" value="' +
      h +
      '"></label>';
    const date = (s) => new Date(s + "T00:00:00Z");
    const diff = (a, b) => (date(b) - date(a)) / 86400000;
    const median = (arr) => {
      const s = arr.slice().sort((a, b) => a - b);
      return s.length
        ? fmt(
            (s[Math.floor(s.length / 2)] + s[Math.floor((s.length - 1) / 2)]) /
              2,
          ) + " j"
        : "—";
    };
    function draw() {
      const o = $("org").value,
        a = $("which").value,
        w = $("week").value,
        t = +$("seuil").value;
      state({ h: t, org: o, a, w });
      $("days").textContent =
        "Seuil inclus · " +
        t +
        " jours" +
        (t === 30 ? " · protocole" : " · exploration");
      const pool = rows
        .filter(
          (r) =>
            (!o || r.org === o) &&
            (w === "" || Math.floor(diff("2026-11-16", r.pub) / 7) === +w),
        )
        .map((r) => {
          const first = a === "premier",
            when = r.dates.at(first ? 0 : -1);
          const v = when ? diff(when, r.acte) : null;
          const lo = r.manque ? (first ? (v ?? 0) : 0) : v,
            hi = r.manque ? (first ? Infinity : (v ?? Infinity)) : v;
          const status = r.manque ? 3 : v > t ? 2 : v + r.g > t ? 1 : 0;
          return { ...r, when, v, lo, hi, status, k: r.id + "-" + r.org };
        })
        .sort(
          (x, y) =>
            Number(x.manque) - Number(y.manque) ||
            x.v - y.v ||
            x.k.localeCompare(y.k),
        );
      const ok = pool.filter((x) => !x.manque),
        n = pool.length;
      const counts = [0, 1, 2, 3].map(
        (i) => pool.filter((x) => x.status === i).length,
      );
      const names = [
        "Acte et publication dans le délai",
        "Publication seule au-delà du seuil",
        "Acte et publication au-delà",
        "Date d’avis incomplète",
      ];
      const colors = [green, rust, "#a3a3a3", "url(#hatch)"];
      const chosen =
        pool.find((x) => x.k === val("ligne")) ||
        pool.find((x) => x.status === 1) ||
        ok[Math.max(0, counts[0] - 1)] ||
        pool[0];
      let svg =
        '<defs><pattern id="hatch" width="7" height="7" patternUnits="userSpaceOnUse"><path d="M0 7L7 0" stroke="#797979" stroke-width="2.5"/></pattern></defs>';
      for (const [j, label] of [
        "Jusqu’à l’acte",
        "Jusqu’à la publication",
      ].entries()) {
        const y = 42 + j * 62,
          v = counts[0] + (1 - j) * counts[1];
        svg +=
          txt(12, y, label, 18, ink, "start", 600) +
          '<rect x="223" y="' +
          (y - 20) +
          '" width="410" height="23" fill="#e6e6e6"/>';
        if (ok.length)
          svg +=
            '<rect x="223" y="' +
            (y - 20) +
            '" width="' +
            (410 * counts[0]) / ok.length +
            '" height="23" fill="' +
            green +
            '"/>';
        if (ok.length && !j)
          svg +=
            '<rect x="' +
            (223 + (410 * counts[0]) / ok.length) +
            '" y="' +
            (y - 20) +
            '" width="' +
            (410 * counts[1]) / ok.length +
            '" height="23" fill="' +
            rust +
            '"/>';
        svg += txt(
          746,
          y,
          ok.length ? v + " / " + ok.length : "—",
          24,
          ink,
          "end",
          600,
        );
      }
      pool.forEach((v, i) => {
        const x = 34 + (i % 16) * 46,
          y = 166 + Math.floor(i / 16) * 43;
        svg +=
          "<g " +
          key(
            v.k,
            v.org +
              " · " +
              (v.manque
                ? "Date incomplète"
                : v.v + " → " + (v.v + v.g) + " jours"),
          ) +
          ">" +
          circle(x, y, 21, "transparent") +
          (v.status === 1
            ? '<rect x="' +
              (x - 12) +
              '" y="' +
              (y - 12) +
              '" width="24" height="24" fill="' +
              rust +
              '"/>'
            : circle(x, y, 13, colors[v.status])) +
          (v === chosen
            ? circle(x, y, 18, "none", 'stroke="' + ink + '" stroke-width="2"')
            : "") +
          "</g>";
      });
      const base = n ? 166 + Math.ceil(n / 16) * 43 : 205;
      if (!n)
        svg += txt(12, 164, "Aucun couple recensé dans cette sélection.", 21);
      names.forEach((s, i) => {
        const x = (i % 2) * 375 + 20,
          y = base + Math.floor(i / 2) * 39;
        svg +=
          (i === 1
            ? '<rect x="' +
              (x - 8) +
              '" y="' +
              (y - 14) +
              '" width="16" height="16" fill="' +
              rust +
              '"/>'
            : circle(x, y - 6, 9, colors[i])) +
          txt(x + 20, y, counts[i] + "  " + s, 17, ink);
      });
      $("legend").innerHTML =
        "<span>Comparer les seuils</span>" +
        [7, 14, 30, 60, 90, 180]
          .map(
            (v) =>
              '<button class="tinybtn" data-key="@' +
              v +
              '" aria-pressed="' +
              (v === t) +
              '">' +
              v +
              " j</button>",
          )
          .join("");
      // Balayage de tous les seuils entiers, à dénominateur constant.
      if (ok.length) {
        const curve = Array.from(
          { length: 366 },
          (_, h) => ok.filter((r) => r.v <= h && h < r.v + r.g).length,
        );
        const max = Math.max(1, ...curve),
          bottom = base + 204;
        svg += txt(
          12,
          base + 92,
          "Combien de cas basculent à chaque seuil ?",
          19,
          ink,
          "start",
          700,
        );
        svg +=
          txt(12, bottom + 4, "0", 15, muted) +
          txt(12, bottom - 82, max, 15, muted);
        svg += path(
          "M40 " + (bottom - 86) + "h695 M40 " + bottom + "h695",
          light,
        );
        const X = (h) => 40 + 1.9 * h;
        for (const h of [0, 30, 90, 180, 270, 365])
          svg += txt(X(h), bottom + 25, h + " j", 15, muted, "middle");
        curve.forEach((v, h) => {
          if (v)
            svg += path(
              "M" + X(h) + " " + bottom + "v-" + (86 * v) / max,
              rust,
              1.9,
            );
        });
        svg +=
          path("M" + X(t) + " " + (bottom + 2) + "v-94", ink, 1.5) +
          circle(X(t), bottom - (86 * curve[t]) / max, 5, ink);
        for (let h = 0; h <= 365; h++)
          svg +=
            "<rect " +
            key("@" + h, h + " j · " + curve[h] + " sur " + ok.length) +
            ' x="' +
            (X(h) - 0.95) +
            '" y="' +
            (bottom - 94) +
            '" width="1.91" height="99" fill="transparent"/>';
      }
      chart(
        svg,
        base + (ok.length ? 244 : 64),
        (o || "Six organismes") +
          " · " +
          a +
          " avis · " +
          $("week").selectedOptions[0].text +
          " · " +
          t +
          " j · " +
          counts[1] +
          (counts[1] > 1 ? " changements sur " : " changement sur ") +
          ok.length,
        "Les barres portent sur les couples entièrement datés. Les signes suivent l’ancienneté de l’avis à la date de l’acte, puis les cas incomplets. Chaque pic indique combien de couples franchissent le seuil entre acte et publication.",
      );
      if (!n) {
        $("detail").innerHTML =
          "<h2>Aucun résultat</h2><p>Aucun avis repéré pour cette sélection. Élargissez la période ou changez d’organisme.</p>";
        return;
      }
      function bounds(pub) {
        const below = (k) =>
          pool.filter((x) => x[k] + (pub ? x.g : 0) <= t).length;
        return below("hi") + " à " + below("lo") + " sur " + n;
      }
      const v = chosen;
      $("detail").innerHTML =
        '<div class="eyebrow">Changements de catégorie</div><div class="num">' +
        (ok.length ? counts[1] + " sur " + ok.length : "Indéterminé") +
        "</div><p>Délais médians depuis l’avis · acte puis publication</p><h2>" +
        median(ok.map((x) => x.v)) +
        " → " +
        median(ok.map((x) => x.v + x.g)) +
        "</h2><h3>Effectifs possibles à " +
        t +
        " jours ou moins</h3><p>Acte · " +
        bounds(false) +
        "<br>Publication · " +
        bounds(true) +
        '</p><div class="callout"><strong>' +
        v.org +
        " · " +
        names[v.status] +
        "</strong><p>Avis cité(s) · " +
        (v.dates.join(", ") || "date inconnue") +
        (v.manque && v.dates.length ? " et date inconnue" : "") +
        "<br>Acte · " +
        v.acte +
        "<br>Publication · " +
        v.pub +
        (v.manque
          ? ""
          : "<br>Délais · " + v.v + " et " + (v.v + v.g) + " jours") +
        "</p>" +
        link("https://www.legifrance.gouv.fr/jorf/id/" + v.id, v.id) +
        '</div><label>Examiner un couple<select id="pick">' +
        pool
          .map(
            (x) =>
              '<option value="' +
              esc(x.k) +
              '" ' +
              (x === v ? "selected" : "") +
              ">" +
              esc(
                x.org +
                  " · " +
                  x.id.slice(-6) +
                  " · " +
                  (x.manque ? "incomplet" : x.v + " → " + (x.v + x.g) + " j"),
              ) +
              "</option>",
          )
          .join("") +
        "</select></label>";
      $("pick").onchange = (e) => {
        select(e.target.value);
        $("pick").focus();
      };
    }
    select = (k) => {
      if (k.startsWith("@")) {
        $("seuil").value = k.slice(1);
        state({ ligne: null });
      } else state({ ligne: k });
      draw();
    };
    $("tools").oninput = () => {
      state({ ligne: null });
      draw();
    };
    draw();
  }

  // Chaque paire appartient à un seul groupe hebdomadaire ou à l'ensemble
  // interhebdomadaire. Le calcul Python de référence parcourt les paires autrement.
  function timeView(source) {
    header(
      "Quand l’ordre des actes s’inverse",
      "04   /   Journal officiel · 16 novembre au 13 décembre 2026",
      "Deux actes sont pris à un jour d’intervalle. Lequel paraît en premier ? Comparez chaque semaine aux quatre semaines réunies, puis changez l’écart entre les dates des actes.",
      "<p>Les quatre semaines vont du lundi au dimanche. Une paire entre dans une semaine si les deux textes y paraissent. En réunissant les semaines, on ajoute les paires dont les publications tombent dans deux semaines différentes. Une inversion signifie que l’acte le plus ancien paraît après le plus récent.</p><p>Le numérateur compte les inversions. Le dénominateur inclut ou exclut les parutions simultanées. Les actes datés du même jour sont toujours exclus. Chaque filtre de nature s’applique aux deux actes. Le calcul global inclut les paires mixtes. Les taux sont pondérés par les effectifs de paires.</p><p>Un acte peut intervenir dans plusieurs paires. Ces observations liées portent sur quatre semaines de parution. Les résultats décrivent cette fenêtre et ne mesurent ni un effet causal ni une tendance annuelle. Les hypothèses ont été formulées après observation.</p>" +
        link(git + "donnees/jorf/textes.csv", "Textes") +
        " · " +
        link(git + "donnees/jorf/sommaires.csv", "Sommaires") +
        " · " +
        link(
          "https://github.com/fraware/frontiere-interet-public/tree/main/atlas/TEMPS.md",
          "Protocole de réplication",
        ),
    );
    // Pour chaque acte initial, dénombrer ses partenaires aux deux écarts.
    // Les actes sans partenaire à l'un des écarts sortent du support commun.
    function compare(rows) {
      const byDay = series(rows, "day");
      const all = [0, 0],
        rev = [0, 0],
        matched = [0, 0],
        inverted = [0, 0],
        weighted = [0, 0];
      let n = 0;
      for (const a of rows) {
        const counts = [2, 3].map((delta, i) => {
          let size = 0,
            r = 0;
          for (const b of byDay.get(a.day + delta) || []) {
            if (a.p === b.p) continue;
            size++;
            if (a.p > b.p) r++;
          }
          all[i] += size;
          rev[i] += r;
          return [size, r];
        });
        if (counts.some(([size]) => !size)) continue;
        n++;
        counts.forEach(([size, r], i) => {
          matched[i] += size;
          inverted[i] += r;
          weighted[i] += r / size;
        });
      }
      const ratio = (numer, denom) =>
        numer.map((x, i) => (denom[i] ? (100 * x) / denom[i] : null));
      return {
        n,
        all,
        rev,
        matched,
        inverted,
        rates: [
          ratio(rev, all),
          ratio(inverted, matched),
          ratio(weighted, [n, n]),
        ],
      };
    }
    function paired() {
      const rows = source.map(([, d, p]) => ({
        day: Date.parse(d) / 86400000,
        p,
      }));
      const full = compare(rows);
      const issues = [...new Set(rows.map((r) => r.p))].sort().map((p) => {
        const { rates, n } = compare(rows.filter((r) => r.p !== p));
        return { p, n, diff: rates[2][1] - rates[2][0] };
      });
      const falls = issues.filter((x) => x.diff < 0).length;
      const change = ([a, b]) => (b > a ? "+" : "") + fmt(b - a) + " pts";
      $("title").textContent = "Une hausse qui devient une baisse";
      document.title = $("title").textContent + " · Frontière";
      $("intro").textContent =
        "Un acte peut être comparé à plusieurs dizaines d’autres. Doit-il peser autant de fois ? Suivez les mêmes actes à deux puis trois jours d’écart et changez la manière de les compter.";
      $("legend").textContent =
        "Part des paires publiées dans l’ordre inverse · Tous les actes · Parutions simultanées exclues";
      const names = [
        "Toutes les paires",
        "Mêmes actes de départ",
        "Même poids par acte",
      ];
      const notes = [
        "Une voix par paire",
        "Une voix par paire",
        fmt(full.n) + " actes de départ",
      ];
      const X = (x) => 243 + 13 * x;
      let svg =
        txt(10, 25, "Qui compte ?", 18, ink, "start", 700) +
        txt(744, 25, "Variation", 17, ink, "end", 700);
      for (const a of [0, 10, 20, 30]) {
        svg +=
          txt(X(a), 25, a + " %", 15, muted, "middle") +
          path("M" + X(a) + " 44v273", light);
      }
      full.rates.forEach(([a, b], i) => {
        const y = 95 + i * 95,
          c = b > a ? rust : green;
        svg +=
          txt(10, y - 4, names[i], 17, ink, "start", 700) +
          txt(10, y + 20, notes[i], 15, muted);
        svg +=
          path("M" + X(a) + " " + y + " H" + X(b), c, 4) +
          circle(X(a), y, 8, paper, 'stroke="' + c + '" stroke-width="3"') +
          circle(X(b), y, 9, c);
        svg +=
          txt(X(a), y - 19, "2 j · " + fmt(a) + " %", 16, ink, "middle", 600) +
          txt(X(b), y + 30, "3 j · " + fmt(b) + " %", 16, c, "middle", 600) +
          txt(746, y + 6, change([a, b]), 18, c, "end", 700);
      });
      svg +=
        path("M10 348H750", light) +
        txt(
          10,
          386,
          "La baisse dépend-elle d’un seul numéro ?",
          21,
          ink,
          "start",
          700,
        );
      svg += txt(
        10,
        415,
        "Variation à poids égal par acte après retrait de chaque date de parution",
        16,
        muted,
      );
      const scale = 22,
        base = 459;
      for (const y of [0, -2, -4, -6]) {
        svg +=
          txt(84, base - scale * y + 5, y + " pts", 15, muted, "end") +
          path("M96 " + (base - scale * y) + "H750", light);
      }
      issues.forEach(({ diff, p }, i) => {
        const x = 110 + 27 * i;
        svg +=
          "<g " +
          key("p" + i, p + " · " + fmt(diff) + " points") +
          ">" +
          path("M" + x + " " + base + "v" + -scale * diff, green, 16) +
          '<rect x="' +
          (x - 12) +
          '" y="445" width="24" height="152" fill="transparent"/></g>';
        if (i % 6 === 0 || i === issues.length - 1)
          svg += txt(
            x,
            616,
            p.slice(8) + "/" + p.slice(5, 7),
            14,
            ink,
            "middle",
          );
      });
      chart(
        svg,
        637,
        "De 2 à 3 jours d’écart · Parutions simultanées exclues · Tous les actes",
        "Le cercle vide représente 2 jours et le plein 3 jours. Chaque barre retire un numéro entier du Journal officiel, puis reconstitue les groupes. Les variations sont calculées avant arrondi.",
      );
      $("detail").innerHTML =
        '<div class="eyebrow">Même poids par acte initial</div><div class="num">' +
        change(full.rates[2]) +
        "</div><p>Le sens de la comparaison dépend du poids accordé à chaque acte.</p><h3>1 · Compter toutes les paires</h3><p>" +
        [0, 1]
          .map(
            (i) =>
              2 +
              i +
              " j · " +
              fmt(full.rev[i]) +
              " inversions sur " +
              fmt(full.all[i]),
          )
          .join("<br>") +
        "</p><h3>2 · Garder les mêmes actes initiaux</h3><p>" +
        fmt(full.n) +
        " actes ont des partenaires aux deux écarts. La hausse persiste.</p><p>" +
        [0, 1]
          .map(
            (i) =>
              2 +
              i +
              " j · " +
              fmt(full.inverted[i]) +
              " sur " +
              fmt(full.matched[i]),
          )
          .join("<br>") +
        '</p><h3>3 · Donner une voix à chacun</h3><p>Pour chaque acte initial, calculez la part de ses partenaires publiés avant lui. Faites ensuite la moyenne de ces parts.</p><div class="callout"><strong>' +
        falls +
        " baisses sur " +
        issues.length +
        ' retraits</strong><p>Ce contrôle mesure la sensibilité à chaque date. Les groupes se recouvrent.</p></div><details id="retraits"><summary>Examiner les retraits</summary><div class="list">' +
        issues
          .map(({ p, n, diff }, i) =>
            item("p" + i, p + " · " + fmt(n) + " actes", fmt(diff) + " pts"),
          )
          .join("") +
        "</div></details>";
      select = (k) => {
        const b = $("detail").querySelector('[data-key="' + k + '"]');
        if (!b) return;
        $("retraits").open = true;
        $("retraits")
          .querySelectorAll("button")
          .forEach((el) => el.setAttribute("aria-pressed", el === b));
        b.scrollIntoView({ block: "nearest" });
      };
    }
    const mode = val("mode") === "poids" ? "poids" : "semaines";
    const tabs =
      '<button data-go="temps" aria-pressed="' +
      (mode === "semaines") +
      '">Comparer les semaines</button><button data-go="poids" aria-pressed="' +
      (mode === "poids") +
      '">2 ou 3 jours · Changer les poids</button>';
    if (mode === "poids") {
      $("tools").innerHTML = tabs;
      paired();
      return;
    }
    const groups = [
      "16 – 22 nov.",
      "23 – 29 nov.",
      "30 nov. – 6 déc.",
      "7 – 13 déc.",
      "Même semaine",
      "Semaines distinctes",
      "Ensemble",
    ];
    const gaps = Array.from({ length: 14 }, (_, i) => i + 1);
    $("tools").innerHTML =
      opt(
        "nature",
        "Nature des deux actes",
        [
          ["TOUS", "Tous les actes"],
          ["ARRETE", "Deux arrêtés"],
          ["DECRET", "Deux décrets"],
        ],
        val("nature", "TOUS"),
        true,
      ) +
      opt(
        "ties",
        "Parutions simultanées",
        [
          ["non", "Exclues"],
          ["oui", "Incluses"],
        ],
        val("egal", "non"),
      ) +
      opt(
        "distance",
        "Écart entre les actes",
        gaps.map((i) => [i, i + " jour" + (i > 1 ? "s" : "")]),
        val("j", "1"),
      ) +
      opt(
        "group",
        "Paires à examiner",
        groups.map((v, i) => [i, v]),
        val("g", "6"),
        true,
      );
    $("tools").insertAdjacentHTML(
      "afterbegin",
      '<div class="actions" style="width:100%">' + tabs + "</div>",
    );
    function compute(nature) {
      const rows = source
        .filter((x) => nature === "TOUS" || x[3] === nature)
        .map(([id, d, p, k, w]) => ({
          id,
          d,
          p,
          k,
          w,
          day: Date.parse(d) / 86400000,
        }));
      const dates = series(rows, "day");
      return gaps.map((delta) => {
        const stats = groups.map(() => ({
          rev: 0,
          same: 0,
          ok: 0,
          witness: null,
        }));
        for (const a of rows)
          for (const b of dates.get(a.day + delta) || []) {
            const kind = a.p > b.p ? "rev" : a.p === b.p ? "same" : "ok";
            for (const i of a.w === b.w ? [a.w, 4, 6] : [5, 6]) {
              const s = stats[i];
              s[kind]++;
              if (kind === "rev" && !s.witness) s.witness = [a, b];
            }
          }
        return stats;
      });
    }
    let previous, table;
    function draw() {
      const nature = $("nature").value,
        egal = $("ties").value,
        j = +$("distance").value,
        g = +$("group").value;
      state({ nature, egal, j, g });
      if (previous !== nature) {
        table = compute(nature);
        previous = nature;
      }
      for (const line of table)
        for (const s of line) {
          s.n = s.rev + s.ok + (egal === "oui" ? s.same : 0);
          s.r = s.n ? s.rev / s.n : null;
        }
      const percent = (s) => (s.r === null ? "—" : fmt(100 * s.r) + " %");
      const line = table[j - 1],
        s = line[g],
        total = line[6];
      const label =
        $("nature").selectedOptions[0].text +
        " · " +
        j +
        " j d’écart · parutions simultanées " +
        $("ties").value.replace("non", "exclues").replace("oui", "incluses");
      $("legend").textContent =
        "Part des paires publiées en ordre inverse · Cliquez sur une ligne ou sur un écart.";
      const rect = (x, y, w, h, c) =>
        '<rect x="' +
        x +
        '" y="' +
        y +
        '" width="' +
        w +
        '" height="' +
        h +
        '" rx="3" fill="' +
        c +
        '"/>';
      let svg =
        txt(10, 26, "Parution", 17, ink, "start", 700) +
        txt(744, 26, "Inversions / paires", 16, muted, "end");
      const limit = Math.max(
        0.5,
        Math.ceil(Math.max(...line.map((a) => a.r || 0)) * 10) / 10,
      );
      for (const u of [0, 0.5, 1]) {
        const x = 202 + u * 248;
        svg +=
          txt(x, 26, fmt(100 * limit * u) + " %", 14, muted, "middle") +
          path("M" + x + " 36v336", light);
      }
      line.forEach((v, i) => {
        const y = 65 + i * 43 + (i >= 4 ? 20 : 0) + (i === 6 ? 12 : 0);
        const color = i === 5 ? rust : i === 6 ? ink : green;
        svg +=
          "<g " +
          key("g" + i, groups[i] + " · " + percent(v)) +
          ">" +
          rect(0, y - 23, 758, 39, i === g ? "#e7e7e7" : "transparent") +
          txt(10, y + 3, groups[i], 17, color, "start", i >= 4 ? 700 : 400);
        if (v.n) svg += rect(202, y - 14, (248 * v.r) / limit, 19, color);
        svg +=
          txt(545, y + 3, percent(v), 19, color, "end", 700) +
          txt(744, y + 3, fmt(v.rev) + " / " + fmt(v.n), 17, ink, "end") +
          "</g>";
      });
      const seriesG = table.map((t) => t[g]);
      const peak = Math.max(
        0.4,
        Math.ceil(10 * Math.max(...seriesG.map((a) => a.r || 0))) / 10,
      );
      svg +=
        txt(
          10,
          414,
          "L’écart entre les actes change-t-il le résultat ?",
          20,
          ink,
          "start",
          700,
        ) + txt(744, 414, groups[g], 17, green, "end", 700);
      for (const f of [0, 0.5, 1]) {
        const y = 596 - 132 * f;
        svg +=
          path("M74 " + y + " H750", light) +
          txt(65, y + 5, fmt(100 * f * peak) + " %", 14, muted, "end");
      }
      seriesG.forEach((v, i) => {
        const x = 98 + i * 48,
          h = (132 * v.r) / peak,
          c = i === j - 1 ? rust : green;
        svg +=
          "<g " +
          key("j" + (i + 1), i + 1 + " j · " + percent(v)) +
          ">" +
          rect(x - 22, 431, 44, 199, "transparent") +
          (v.n
            ? rect(x - 15, 596 - h, 30, h, c) +
              txt(x, 587 - h, fmt(v.r * 100), 14, c, "middle", 600)
            : txt(x, 580, "—", 15, muted, "middle")) +
          txt(x, 619, i + 1 + " j", 15, c, "middle", 700) +
          "</g>";
      });
      chart(
        svg,
        637,
        label + " · " + groups[g] + " · " + percent(s),
        "Les quatre premières lignes regroupent les paires parues dans une même semaine. Leur somme donne « Même semaine ». La ligne suivante ajoute les paires qui franchissent une frontière entre semaines. Un tiret indique un dénominateur nul.",
      );
      const cmp = (a, b) => a.rev * b.n - b.rev * a.n;
      const weeks = line.slice(0, 4);
      const above =
        weeks.every((w) => w.n) && total.n
          ? weeks.every((w) => cmp(total, w) > 0)
          : null;
      const rises = gaps
        .slice(1)
        .filter(
          (d) =>
            seriesG[d - 1].n &&
            seriesG[d - 2].n &&
            cmp(seriesG[d - 1], seriesG[d - 2]) > 0,
        );
      const pair = s.witness;
      $("detail").innerHTML =
        '<div class="eyebrow">' +
        groups[g] +
        " · " +
        j +
        ' j d’écart</div><div class="num">' +
        percent(s) +
        "</div><p>" +
        fmt(s.rev) +
        " inversions · " +
        fmt(s.ok) +
        " ordres conservés<br>" +
        fmt(s.same) +
        ' parutions simultanées</p><h3>Le taux global dépasse-t-il celui de chacune des quatre semaines ?</h3><div class="callout">' +
        (above === null
          ? "Comparaison incomplète."
          : (above ? "Oui. " : "Non. ") +
            percent(total) +
            " sur quatre semaines, avec un maximum hebdomadaire de " +
            percent(weeks.reduce((a, b) => (cmp(a, b) > 0 ? a : b))) +
            ".") +
        "</div><h3>Le taux décroît-il toujours avec l’écart ?</h3><p>" +
        (rises.length
          ? "Non. Sélectionnez une hausse pour l’examiner."
          : seriesG.some((v) => !v.n)
            ? "Comparaison incomplète."
            : "Aucune hausse entre 1 et 14 jours.") +
        "</p>" +
        rises
          .map((d) =>
            item(
              "j" + d,
              d - 1 + " → " + d + " j",
              percent(seriesG[d - 2]) + " → " + percent(seriesG[d - 1]),
              d === j,
            ),
          )
          .join("") +
        (pair
          ? "<h3>Une paire inversée</h3>" +
            pair
              .map(
                (x) =>
                  '<div class="callout"><strong>' +
                  (x.k === "DECRET" ? "Décret" : "Arrêté") +
                  " du " +
                  x.d +
                  "</strong><br>Parution le " +
                  x.p +
                  "<br>" +
                  link("https://www.legifrance.gouv.fr/jorf/id/" + x.id, x.id) +
                  "</div>",
              )
              .join("")
          : "<h3>Aucune inversion dans ce groupe</h3>") +
        '<button id="dataCSV">Télécharger les effectifs · CSV ↓</button><p><small>Analyse exploratoire · Hypothèses à répliquer.</small></p>';
      $("dataCSV").onclick = () => {
        const csv =
          [
            "nature,ecart_jours,publication,inverse,conserve,simultane",
            ...table.flatMap((t, i) =>
              t.map((v, k) =>
                [
                  nature,
                  i + 1,
                  [
                    "S1",
                    "S2",
                    "S3",
                    "S4",
                    "même semaine",
                    "semaines distinctes",
                    "ensemble",
                  ][k],
                  v.rev,
                  v.ok,
                  v.same,
                ].join(","),
              ),
            ),
          ].join("\n") + "\n";
        const a = document.createElement("a");
        a.download = "Frontiere-ordres-" + nature + ".csv";
        a.href = URL.createObjectURL(
          new Blob([csv], { type: "text/csv;charset=utf-8" }),
        );
        a.click();
        setTimeout(() => URL.revokeObjectURL(a.href), 1000);
      };
    }
    select = (k) => {
      $(k[0] === "g" ? "group" : "distance").value = k.slice(1);
      draw();
    };
    $("tools").oninput = draw;
    draw();
  }
  function evidenceView(rows) {
    const labels = {
      passage: "Passage",
      mixte: "Accès mixte",
      extrait: "Extrait indexé",
    };
    const names = {
      S001: [
        "France compétences · langage R",
        "Une simulation utilisée par le service, avec sa date et son auteur, permettrait de distinguer appui extérieur et reprise interne.",
      ],
      S011: [
        "DGA · concours",
        "Un dossier de concours reliant besoin, affectation et premier travail utilisé permettrait de vérifier la durée annoncée.",
      ],
      S016: [
        "IGN · intelligence artificielle",
        "Un relevé par mission des recrutements et du temps consacré à l’IA permettrait de comparer les objectifs aux moyens réellement déployés.",
      ],
      S018: [
        "Météo-France · prévision",
        "Un journal de production indiquerait quand les prévisionnistes ont commencé à utiliser les sorties du modèle.",
      ],
      S024: [
        "Saint-Brieuc · conseil scientifique",
        "Une saisine accompagnée de la réponse et de la décision permettrait d’évaluer ce que les avis directs ont remplacé.",
      ],
      S038: [
        "Mayotte · eau",
        "Un livrable technique daté et repris par le service permettrait de passer de la prise de fonctions à une première contribution observée.",
      ],
      S042: [
        "ASNR · expertise nucléaire",
        "Une ventilation des entrées, sorties et affectations par spécialité permettrait de suivre la capacité disponible.",
      ],
      S049: [
        "Outre-mer · climat",
        "Une décision locale citant les projections permettrait de dater un usage par une collectivité.",
      ],
      S027: [
        "PFAS · fertilisants",
        "Comparer les versions de la circulaire avant et après la remise du rapport aiderait à identifier les recommandations reprises.",
      ],
      S050: [
        "Météo-France · calcul intensif",
        "Un essai sur une charge identique puis un relevé de production permettraient de vérifier le gain attendu et son usage.",
      ],
    };
    header(
      "Que prouve chaque document ?",
      "05   /   Mobilisation des compétences · 10 dossiers",
      "Choisissez une fiche. Retrouvez la pièce, le passage à examiner et ce qui manque pour dater un usage. Essayez ensuite de retirer une adresse citée par plusieurs fiches.",
      "<p>Les 45 fiches reprennent les chronologies corrigées. Les formes indiquent le mode de lecture au 20 décembre 2026. Le relevé d’accès du 22 décembre porte sur les adresses historiques, hors nouveaux liens. Il indique si le document a pu être consulté, sans garantir sa disponibilité actuelle ni valider son contenu. Les huit contrôles complémentaires du 22 décembre sont signalés séparément. La relecture humaine indépendante reste à conduire.</p><p>Une adresse commune signale un document réutilisé. Plusieurs adresses peuvent reprendre le même témoignage. Le retrait simule la perte de la première adresse de la fiche, sans retirer les autres accès ni juger la validité du fait. Les dates peuvent désigner une prévision, un témoignage rétrospectif ou une publication.</p>" +
        link(
          "https://github.com/fraware/frontiere-interet-public/blob/00e68d59b600ca82522a8c497e01c3edcadab62e/docs/CHRONOLOGIES.md",
          "Chronologies et rectifications",
        ) +
        " · " +
        link(
          git + "evaluation/PROTOCOLE_RELECTURE_SOURCES_HISTORIQUES_V1.md",
          "Protocole indépendant",
        ),
    );
    const groups = series(rows, "dossier");
    const initial = rows.find((x) => x.id === val("ev")) || rows[0];
    const main = (x) => x.pieces[0].url;
    const sourceGroups = series(
      rows.map((x) => ({ ...x, url: main(x) })),
      "url",
    );
    $("tools").innerHTML =
      opt(
        "caseId",
        "Dossier",
        [...groups.keys()].map((k) => [k, names[k][0]]),
        initial.dossier,
        true,
      ) +
      '<label>Fiche<select id="entry"></select></label>' +
      opt(
        "filterProof",
        "Mettre en évidence",
        [
          ["tous", "Toutes les fiches"],
          ["fragile", "Extraits et accès mixtes"],
          ["lacune", "Aucun accès historique confirmé"],
          ["partage", "Première adresse réutilisée"],
          ["retrait", "Retirer l’adresse sélectionnée"],
        ],
        val("filtre", "tous"),
        true,
      );
    function draw(x) {
      const mode = $("filterProof").value;
      state({ ev: x.id, filtre: mode });
      $("caseId").value = x.dossier;
      $("entry").innerHTML = groups
        .get(x.dossier)
        .map(
          (a) =>
            '<option value="' +
            esc(a.id) +
            '" ' +
            (a.id === x.id ? "selected" : "") +
            ">" +
            esc(a.id + " · " + a.date) +
            "</option>",
        )
        .join("");
      const related = sourceGroups.get(main(x));
      const hit = (a) =>
        mode === "tous" ||
        (mode === "lacune"
          ? a.pieces.every((p) => p.acces === "acces_non_confirme")
          : mode === "fragile"
            ? a.mode !== "passage"
            : mode === "partage"
              ? sourceGroups.get(main(a)).length > 1
              : main(a) === main(x));
      const count = rows.filter(hit).length;
      const title = $("filterProof").selectedOptions[0].text;
      $("legend").textContent =
        title + " · " + count + " sur " + rows.length + " fiches";
      let body =
        txt(12, 28, "Dossiers", 16, muted) +
        txt(358, 28, "Fiches dans l’ordre du registre", 16, muted);
      const mark = (kind, cx, cy, color) =>
        kind === "passage"
          ? circle(cx, cy, 12, color)
          : kind === "mixte"
            ? '<rect x="' +
              (cx - 10) +
              '" y="' +
              (cy - 10) +
              '" width="20" height="20" fill="' +
              color +
              '"/>'
            : '<path d="M' +
              cx +
              " " +
              (cy - 14) +
              'l14 14 -14 14 -14 -14Z" fill="' +
              color +
              '"/>';
      let i = 0;
      for (const [k, items] of groups) {
        const y = 61 + i++ * 44;
        body +=
          path("M12 " + (y + 22) + "H748", light) +
          txt(
            12,
            y + 5,
            names[k][0],
            17,
            k === x.dossier ? green : ink,
            "start",
            k === x.dossier ? 700 : 400,
          );
        items.forEach((a, j) => {
          const cx = 373 + 49 * j;
          const c = hit(a)
            ? mode === "retrait"
              ? rust
              : a.mode === "passage"
                ? green
                : a.mode === "mixte"
                  ? "#464646"
                  : rust
            : "#d5d5d5";
          body +=
            "<g " +
            key(a.id, a.id + " · " + a.date + " · " + labels[a.mode]) +
            ">" +
            circle(cx, y, 21, "transparent") +
            mark(a.mode, cx, y, c) +
            (x === a
              ? circle(
                  cx,
                  y,
                  18,
                  "none",
                  'stroke="' + ink + '" stroke-width="2"',
                )
              : "") +
            "</g>";
        });
      }
      Object.keys(labels).forEach((m, j) => {
        const cx = [26, 268, 488][j];
        body +=
          mark(m, cx, 522, [green, "#464646", rust][j]) +
          txt(
            cx + 23,
            528,
            labels[m] + " · " + rows.filter((a) => a.mode === m).length,
            16,
          );
      });
      body +=
        txt(
          12,
          577,
          x.id + "   /   " + x.date + "   ·   " + names[x.dossier][0],
          18,
          ink,
          "start",
          700,
        ) +
        txt(
          12,
          610,
          "Première adresse commune à " +
            related.length +
            " fiche" +
            (related.length > 1 ? "s" : "") +
            "   ·   " +
            new URL(main(x)).hostname,
          16,
          muted,
        );
      chart(
        body,
        635,
        title + " · " + count + " sur 45 · " + x.id,
        "Les positions indiquent le rang des fiches, sans échelle de temps. Les formes décrivent la lecture initiale. " +
          (mode === "retrait"
            ? "Les fiches signalées en gris moyen perdent leur première adresse. Les autres accès doivent être examinés séparément."
            : "Le cercle extérieur indique la sélection."),
      );
      const c = x.controle;
      const claim = x.id === "S018-E04" ? c.constat : x.fait;
      $("detail").innerHTML =
        '<div class="eyebrow">' +
        esc(
          x.id +
            " · " +
            labels[x.mode] +
            (x.rectifie ? " · Rectification" : ""),
        ) +
        "</div><h2>" +
        esc(names[x.dossier][0]) +
        "</h2><p><strong>" +
        esc(x.date) +
        "</strong> · " +
        esc(claim) +
        "</p><h3>Vérifier la pièce</h3>" +
        x.pieces
          .map(
            (p, j) =>
              '<div class="callout">' +
              link(p.url, p.localisation) +
              "<br><small>22 déc. · " +
              {
                consultable: "Document consultable",
                document_retrouve: "Document retrouvé par recherche",
                acces_non_confirme: "Accès non confirmé",
              }[p.acces] +
              "</small>" +
              (p.point_precis_etaye
                ? "<p>" + esc(p.point_precis_etaye) + "</p>"
                : "") +
              (j === 0 && mode === "retrait"
                ? "<small>Adresse retirée dans la simulation</small>"
                : "") +
              "</div>",
          )
          .join("") +
        "<h3>Lecture du 20 décembre</h3><p>" +
        esc(x.observation) +
        '</p><p class="rust">' +
        esc(x.limite) +
        "</p>" +
        (c
          ? "<h3>Contrôle du 22 décembre</h3><p>" +
            (claim === c.constat ? "" : esc(c.constat) + " ") +
            (c.url ? link(c.url, c.repere) : esc(c.repere)) +
            "</p>"
          : "") +
        (x.id === "S018-E04"
          ? '<p><a href="#vue=capacites&obs=ARO01">Le rapport d’activité 2024 précise le rôle du Lab IA →</a></p>'
          : "") +
        "<h3>Quelle pièce changerait la conclusion ?</h3><p>" +
        esc(names[x.dossier][1]) +
        "</p><h3>Même première adresse · " +
        related.length +
        "</h3>" +
        related
          .map((a) =>
            item(a.id, a.id + " · " + a.date, labels[a.mode], a.id === x.id),
          )
          .join("") +
        '<p><small>Sélection raisonnée · Relecture humaine indépendante en attente.</small></p><button id="review">Préparer une objection ↓</button>';
      $("review").onclick = () => {
        const lines = [
          "Frontière · Examen public · 22 décembre 2026",
          x.id + " · " + x.date,
          claim,
          ...x.pieces.map((p) => p.localisation + "\n" + p.url),
          c?.url || "",
          x.limite,
          "",
          "Point contesté",
          "",
          "Pièce et localisation précise",
          "",
          "Proposition de correction",
          "",
          "Conséquence sur la conclusion",
          "",
          "Note locale · Aucune transmission automatique. Ce formulaire ne vaut pas relecture indépendante.",
        ];
        const a = document.createElement("a");
        a.href = URL.createObjectURL(
          new Blob([lines.join("\n")], { type: "text/plain;charset=utf-8" }),
        );
        a.download = "Frontiere-" + x.id + ".txt";
        a.click();
        setTimeout(() => URL.revokeObjectURL(a.href), 1000);
      };
    }
    select = (id) => draw(rows.find((x) => x.id === id) || initial);
    $("tools").oninput = (e) =>
      e.target.id === "caseId"
        ? draw(groups.get(e.target.value)[0])
        : select($("entry").value);
    draw(initial);
  }
  function capacityView({ taches, sources, observations }) {
    const tasks = Object.values(taches),
      raw = series(observations, "tache");
    const docs =
      "https://github.com/fraware/frontiere-interet-public/tree/main/capacites";
    const levels = [
      "Toutes les dates",
      "Faits datés",
      "Faits avec objet",
      "Exécutions datées",
    ];
    const traces = {
      delegation: "Prestation confiée",
      formation: "Formation",
      deploiement: "Déploiement",
      execution: "Exécution",
      obstacle: "Obstacle",
      reprise: "Rappel historique",
      decision: "Décision",
      declaration: "Déclaration",
      constat: "Constat",
      production: "Production",
      diffusion: "Diffusion",
      sans_objet: "Sans objet",
      essai: "Essai",
    };
    header(
      "Qui peut reprendre la tâche ?",
      "06   /   Capacités publiques · 2008 – 2026",
      "Deux dates dans un dossier ne suffisent pas à établir deux usages. Resserrez le critère, retirez une source, puis ouvrez une tâche pour examiner ce qui reste à éprouver.",
      "<p>Neuf tâches choisies pour comparer des situations différentes. Les points suivent le registre et leur espacement ne mesure pas une durée. Une date de fait situe l’événement, même décrit ultérieurement. Une date de document situe la pièce lorsqu’on ne date pas séparément le fait. Une année ou un mois garde sa précision originale.</p><p>Une tâche est retenue à partir de deux libellés de dates distincts. Le troisième filtre écarte les exercices sans objet. Le dernier garde les seules exécutions dont le fait est daté. Un retrait écarte toutes les lignes citant la pièce, même en complément. Il ne prouve pas qu’elles seraient impossibles à documenter autrement.</p><p>Les quatre épreuves prévues portent sur le travail courant, un incident, la relève puis le maintien. Aucune série complète d’épreuves n’est disponible. Un point gris marque une exclusion du calcul. Sur les trois tâches avec exécutions répétées du corpus complet, deux ont des pièces principales distinctes. Dans les deux cas, elles viennent du même organisme.</p>" +
        link(
          "https://frontiere-observatoire-public.onrender.com/trajectoires.html",
          "Explorer les 50 trajectoires",
        ) +
        " · " +
        link(docs, "Corpus et protocole") +
        " · " +
        link(docs + "/observations.csv", "Observations"),
    );
    const first =
      observations.find((o) => o.id === val("obs")) || observations[0];
    $("tools").innerHTML =
      opt(
        "task",
        "Tâche",
        tasks.map((t) => [t.id, t.nom]),
        first.tache,
        true,
      ) +
      opt(
        "rule",
        "Deux dates au minimum",
        levels.map((s, i) => [i, s]),
        val("niveau", "1"),
      ) +
      opt(
        "omit",
        "Retirer une pièce",
        [
          ["", "Conserver les 20 pièces"],
          ...Object.values(sources).map((s) => [
            s.id,
            s.id + " · " + s.producteur,
          ]),
        ],
        val("sans"),
        true,
      );
    function draw(obs) {
      const t = taches[obs.tache],
        cut = $("omit").value,
        level = +$("rule").value;
      $("task").value = t.id;
      state({ obs: obs.id, sans: cut, niveau: level });
      const included = (o, i) =>
        !(cut && (o.source === cut || o.complement === cut)) &&
        (!i || o.horloge === "fait") &&
        (i < 2 || o.trace !== "sans_objet") &&
        (i < 3 || o.trace === "execution");
      const count = (task, i) =>
        new Set(
          raw
            .get(task.id)
            .filter((o) => included(o, i))
            .map((o) => o.date),
        ).size;
      const totals = levels.map(
        (_, i) => tasks.filter((task) => count(task, i) >= 2).length,
      );
      const rect = (x, y, w, h, c) =>
        '<rect x="' +
        x +
        '" y="' +
        y +
        '" width="' +
        w +
        '" height="' +
        h +
        '" rx="5" fill="' +
        c +
        '"/>';
      let svg = "";
      levels.forEach((s, i) => {
        const x = 9 + i * 188,
          c = i === level ? green : ink;
        svg +=
          "<g " +
          key("n" + i, s + " · " + totals[i] + " tâches") +
          ">" +
          rect(x, 10, 177, 106, i === level ? green : "#eaeaea") +
          txt(x + 12, 39, s, 16, i === level ? "white" : c, "start", 700) +
          txt(
            x + 12,
            91,
            totals[i] + " / 9",
            36,
            i === level ? "white" : c,
            "start",
            700,
          ) +
          "</g>";
      });
      svg +=
        txt(17, 154, "Tâche", 16, muted) +
        txt(387, 154, "Observations", 16, muted) +
        txt(737, 154, "Dates retenues", 16, muted, "end");
      tasks.forEach((task, i) => {
        const y = 188 + 48 * i,
          n = count(task, level);
        svg +=
          "<g " +
          key("t" + task.id, task.unite + " · " + task.nom) +
          ">" +
          rect(6, y - 22, 746, 44, task === t ? "#e7e7e7" : "transparent") +
          txt(16, y - 2, task.nom, 17, task === t ? green : ink, "start", 700) +
          txt(16, y + 16, task.unite, 14, muted) +
          txt(
            735,
            y + 6,
            n + " / " + new Set(raw.get(task.id).map((a) => a.date)).size,
            18,
            n >= 2 ? green : muted,
            "end",
            700,
          ) +
          "</g>";
        raw.get(task.id).forEach((a, j) => {
          const x = 400 + 47 * j,
            active = included(a, level),
            c = active ? (a.horloge === "fait" ? green : rust) : "#cccccc";
          svg +=
            "<g " +
            key(a.id, a.date + " · " + traces[a.trace] + " · " + a.source) +
            ">" +
            circle(x, y, 21, "transparent") +
            (a.horloge === "fait"
              ? circle(x, y, 11, c)
              : rect(x - 10, y - 10, 20, 20, c)) +
            (a === obs
              ? circle(
                  x,
                  y,
                  17,
                  "none",
                  'stroke="' + ink + '" stroke-width="2"',
                )
              : "") +
            "</g>";
        });
      });
      svg +=
        circle(28, 622, 9, green) +
        txt(46, 627, "Fait daté", 16) +
        rect(166, 613, 18, 18, rust) +
        txt(193, 627, "Date du document", 16) +
        circle(405, 622, 9, "#cccccc") +
        txt(421, 627, "Hors calcul", 16) +
        txt(735, 627, "Rang sans échelle de temps", 14, muted, "end");
      $("legend").textContent =
        totals[level] +
        " tâches sur 9 avec deux dates au moins · " +
        (cut ? "Retrait de " + cut : "Toutes les pièces");
      chart(
        svg,
        652,
        levels[level] +
          " · " +
          (cut ? "Sans " + cut : "Toutes les pièces") +
          " · " +
          t.unite +
          " · " +
          obs.id,
        "Les points sont ordonnés par fiche. Le dénominateur compte les dates distinctes du dossier initial. Aucune des neuf tâches n’a fait l’objet des quatre épreuves d’autonomie de Frontière.",
      );
      const pieces = [obs.source, obs.complement]
        .filter(Boolean)
        .map((k) => {
          const s = sources[k];
          return (
            "<p>" +
            link(s.url, k + " · " + s.producteur + " · " + s.titre) +
            (cut === k ? " <strong>Retirée</strong>" : "") +
            "</p>"
          );
        })
        .join("");
      $("detail").innerHTML =
        '<div class="eyebrow">' +
        esc(t.unite) +
        "</div><h2>" +
        esc(t.nom) +
        "</h2><p>" +
        esc(t.perimetre) +
        '</p><div class="list">' +
        raw
          .get(t.id)
          .map((o) =>
            item(
              o.id,
              o.date + " · " + traces[o.trace],
              included(o, level) ? o.source : "hors calcul",
              o === obs,
            ),
          )
          .join("") +
        '</div><div class="callout"><strong>' +
        obs.id +
        " · " +
        (obs.horloge === "fait" ? "Fait daté" : "Date du document") +
        "</strong><p>" +
        esc(obs.fait) +
        "</p>" +
        pieces +
        "<small>" +
        esc(obs.repere) +
        '</small></div><p class="rust">' +
        esc(t.limite) +
        "</p><h3>Épreuve proposée · à réaliser</h3><p>" +
        esc(t.epreuve) +
        ".</p><p><strong>Appui à retirer</strong> · " +
        esc(t.appui) +
        "</p><p><strong>Réussite</strong> · " +
        esc(t.critere) +
        ".</p>";
      select = (k) => {
        if (k.startsWith("n")) {
          $("rule").value = k.slice(1);
          return draw(obs);
        }
        if (k.startsWith("t")) return draw(raw.get(k.slice(1))[0]);
        draw(observations.find((o) => o.id === k) || obs);
      };
      $("tools").oninput = (e) =>
        draw(e.target.id === "task" ? raw.get(e.target.value)[0] : obs);
    }
    draw(first);
  }
  async function go(id, fromHash = false) {
    const n = ++stamp;
    view = [
      "carte",
      "liens",
      "achats",
      "delais",
      "temps",
      "preuves",
      "capacites",
    ].includes(id)
      ? id
      : "carte";
    params = fromHash
      ? new URLSearchParams(location.hash.slice(1))
      : new URLSearchParams();
    if (id === "poids") {
      view = "temps";
      params.set("mode", "poids");
    }
    state({ vue: view });
    document
      .querySelectorAll("nav button")
      .forEach((b) =>
        b.setAttribute(
          "aria-pressed",
          b.dataset.go === (view === "liens" ? "achats" : view),
        ),
      );
    document.querySelector(".grid").classList.remove("searching");
    $("tools").oninput = null;
    select = null;
    try {
      const data = await load(view);
      if (n !== stamp) return;
      if (view === "carte") mapView(data);
      else if (view === "delais") delayView(data);
      else if (view === "capacites") capacityView(data);
      else if (view === "preuves") evidenceView(data);
      else if (view === "temps") timeView(data);
      else graphView(data, view === "achats");
    } catch (err) {
      $("message").textContent =
        "La lecture des données a échoué. Utilisez un navigateur récent et vérifiez les fichiers de l’atlas.";
      console.error(err);
    }
  }
  function openHash() {
    go(new URLSearchParams(location.hash.slice(1)).get("vue"), true);
  }
  window.addEventListener("hashchange", openHash);
  document.addEventListener("click", (e) => {
    const target = e.target.closest("[data-key],[data-go]");
    if (!target) return;
    if (target.dataset.go) go(target.dataset.go);
    else if (select) select(target.dataset.key);
  });
  $("chart").onpointermove = (e) => {
    const m = e.target.closest("[data-label]"),
      tip = $("hover");
    tip.hidden = !m;
    if (!m) return;
    const rect = $("plate").getBoundingClientRect();
    tip.textContent = m.dataset.label;
    tip.style.left =
      Math.max(
        0,
        Math.min(rect.width - tip.offsetWidth, e.clientX - rect.left + 10),
      ) + "px";
    tip.style.top =
      Math.max(0, e.clientY - rect.top - tip.offsetHeight - 14) + "px";
  };
  $("chart").onpointerleave = () => ($("hover").hidden = true);
  $("reset").onclick = () => go(view);
  $("share").onclick = async () => {
    const local = !/^https?:$/.test(location.protocol);
    const value = local ? "#" + params : location.href;
    try {
      await navigator.clipboard.writeText(value);
      $("message").textContent = local
        ? "Sélection copiée. Envoyez le fichier et ce code à saisir dans « Ouvrir une sélection »."
        : "Lien de la sélection copié.";
    } catch {
      $("message").textContent = value;
    }
  };
  if (!/^https?:$/.test(location.protocol)) {
    const b = document.createElement("button");
    b.textContent = "Ouvrir une sélection";
    b.onclick = () => {
      const s = prompt("Collez le code de sélection.");
      if (s?.startsWith("#") && s.length < 1500) location.hash = s;
    };
    $("share").before(b);
  }
  $("image").onclick = async () => {
    try {
      const svg = $("chart").querySelector("svg").cloneNode(true);
      const h = svg.viewBox.baseVal.height;
      svg.setAttribute("width", "1520");
      svg.setAttribute("height", String(h * 2));
      const img = new Image();
      img.src =
        "data:image/svg+xml;charset=utf-8," +
        encodeURIComponent(new XMLSerializer().serializeToString(svg));
      await img.decode();
      const canvas = document.createElement("canvas");
      canvas.width = 1680;
      canvas.height = 2 * (h + 265);
      const c = canvas.getContext("2d");
      c.scale(2, 2);
      c.fillStyle = paper;
      c.fillRect(0, 0, 840, h + 265);
      c.fillStyle = green;
      c.font = "bold 17px Arial";
      c.fillText(
        "FRONTIÈRE     /     " + $("tag").textContent.toUpperCase(),
        40,
        40,
        760,
      );
      c.fillStyle = ink;
      c.font = "bold 18px Arial";
      c.fillText($("title").textContent, 40, 87, 760);
      c.font = "18px Arial";
      c.fillText(caption, 40, 125, 760);
      c.drawImage(img, 40, 149, 760, h);
      c.fillStyle = muted;
      c.font = "16px Arial";
      c.fillText(
        view === "capacites"
          ? "Frontière · 22 déc. 2026 · Couverture documentaire, autonomie non testée."
          : view === "preuves"
            ? "Frontière · 20 déc. 2026 · Lecture documentaire, relecture indépendante en attente."
            : view === "carte"
              ? "RNSR · Octobre 2026 · Localisation communale, disponibilité inconnue."
              : view === "delais"
                ? "DILA · 16 nov. – 13 déc. 2026 · Barres sur cas datés. Seuil initial de 30 jours."
                : view === "temps"
                  ? "DILA · 16 nov. – 13 déc. 2026 · Paires liées, comparaison exploratoire."
                  : view === "achats"
                    ? "BOAMP · Sept. – déc. 2026 · Liens documentés, sélection partielle."
                    : "DILA · Octobre 2026 · Rattachements administratifs directs.",
        40,
        h + 190,
        760,
      );
      c.fillText(
        "Méthode et données  ·  github.com/fraware/frontiere-interet-public/tree/main/atlas",
        40,
        h + 225,
        760,
      );
      const a = document.createElement("a");
      a.download = "Frontiere-" + view + ".png";
      a.href = canvas.toDataURL();
      a.click();
    } catch {
      $("message").textContent = "Export indisponible sur ce navigateur.";
    }
  };
  $("zoom").onclick = () => {
    const large = $("chart").classList.toggle("large");
    $("zoom").textContent = large ? "Réduire" : "Agrandir";
  };
  openHash();
})();
