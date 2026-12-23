/* Une ligne par tâche. Les dates imprécises occupent tout leur intervalle. */
(() => {
  const trouver = id => document.getElementById(id);
  const lignes = JSON.parse(trouver("chroniques").textContent);
  const graphe = trouver("chronologie");
  const choix = trouver("tache");
  const debut = Date.UTC(2000, 0, 1);
  const fin = Date.UTC(2027, 0, 1);
  const jour = 86400000;
  const x = t => 20 + 500 * (t - debut) / (fin - debut);
  const y = i => 27 + 6 * i;
  const calques = [];

  function tracer(parent, type, attributs) {
    const element = document.createElementNS(graphe.namespaceURI, type);
    for (const [k,v] of Object.entries(attributs)) element.setAttribute(k, v);
    parent.append(element);
    return element;
  }
  for (const annee of [2000, 2005, 2010, 2015, 2020, 2026]) {
    const position = x(Date.UTC(annee, 0, 1));
    tracer(graphe, "path", {d: `M${position} 20V328`, stroke: "#ddd"});
    tracer(graphe, "text", {x: position, y: 13, "text-anchor": "middle",
      "font-size": 13, fill: "#555"}).textContent = annee;
  }
  const marque = tracer(graphe, "rect", {width: 540, height: 6, fill: "#d8d8d8"});
  lignes.forEach(([code, unite, nom, observations], i) => {
    choix.add(new Option(unite + " · " + nom, code));
    const g = tracer(graphe, "g", {transform: `translate(0 ${y(i)})`});
    calques.push(g);
    const points = observations.map(([a,b]) => [x(Date.parse(a)), x(Date.parse(b)+jour)]);
    const borne = Math.max(...points.map(p => p[1]));
    tracer(g, "path", {d: `M${points[0][0]} 0H${borne}`, stroke: "#999",
      "stroke-dasharray": "1 2"});
    observations.forEach(([, , nature, id], j) => {
      const [a,b] = points[j];
      const attributs = {fill: nature === "fait" ? "#151515" : "white",
        stroke: "#151515", "data-observation": id};
      if (b-a > 4) {
        tracer(g, "rect", {...attributs, x:a, y:-1.6, width:b-a, height:3.2});
      } else {
        tracer(g, "circle", {...attributs, cx:(a+b)/2, cy:0, r:1.75});
      }
    });
  });
  function afficher(i) {
    const [code, unite, nom, observations] = lignes[i];
    choix.selectedIndex = i;
    marque.setAttribute("y", y(i)-3);
    calques.forEach((g, j) => g.setAttribute("opacity", i === j ? 1 : .79));
    const lien = trouver("ouvrir");
    lien.href = "./trajectoires.html#cas=" + code;
    lien.textContent = "Ouvrir le dossier " + code;
    const n = observations.filter(o => o[2] === "fait").length;
    const premiere = observations[0][0].slice(0, 4);
    const derniere = Math.max(...observations.map(o => Number(o[1].slice(0, 4))));
    const periode = Number(premiere) === derniere ? premiere : premiere + "–" + derniere;
    trouver("mesure").textContent = periode + " · " + observations.length + " observations, dont " +
      n + (n === 1 ? " fait daté" : " faits datés");
    trouver("selection").textContent = unite + " · " + nom;
  }
  function pointer(e) {
    const cadre = graphe.getBoundingClientRect();
    const i = Math.round(((e.clientY - cadre.top) * 332 / cadre.height - y(0)) / 6);
    if (i >= 0 && i < lignes.length && i !== choix.selectedIndex) afficher(i);
  }
  graphe.addEventListener("click", pointer);
  choix.onchange = () => afficher(choix.selectedIndex);
  trouver("avant").onclick = () => afficher((choix.selectedIndex + lignes.length - 1) % lignes.length);
  trouver("apres").onclick = () => afficher((choix.selectedIndex + 1) % lignes.length);
  afficher(lignes.findIndex(l => l[0] === "FAC"));
  trouver("planche").hidden = false;
})();
