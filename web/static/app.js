"use strict";

/* ========================================================================
   Sac à Dos Lab — logique de l'interface (JS natif, sans dépendance).
   Appelle l'API du serveur stdlib, qui appelle le cœur `sac_a_dos`.
   ======================================================================== */

// Icônes SVG (style Lucide) — jamais d'emoji.
const SVG = {
  box: '<path d="M21 8 12 3 3 8l9 5 9-5Z"/><path d="M3 8v8l9 5 9-5V8"/><path d="M12 13v8"/>',
  tent: '<path d="m3 20 9-15 9 15"/><path d="M12 5v15"/><path d="m3 20 9-5 9 5"/>',
  bed: '<path d="M2 20v-8a2 2 0 0 1 2-2h16a2 2 0 0 1 2 2v8"/><path d="M2 16h20"/><path d="M6 10V7a1 1 0 0 1 1-1h10a1 1 0 0 1 1 1v3"/>',
  flame: '<path d="M8.5 14.5A3.5 3.5 0 0 0 12 18a3.5 3.5 0 0 0 3.5-3.5c0-1.6-.6-2.2-1.6-3.2-1.3-1.3-1.4-2.8-1.4-2.8s-1.9 1-2.9 2.9c-.6 1.1-1.1 2-1.1 3.1Z"/>',
  droplet: '<path d="M12 2.7 6.8 8a7.3 7.3 0 1 0 10.4 0Z"/>',
  star: '<path d="m12 3 2.9 5.9 6.5.9-4.7 4.6 1.1 6.5L12 17.8 6.2 21l1.1-6.5L2.6 9.8l6.5-.9Z"/>',
};

// Scénarios « du quotidien » : relabellisation PUREMENT visuelle des instances
// officielles (les poids et valeurs ne sont jamais modifiés).
const SCENARIOS = {
  cours_3: {
    titre: "Sac de randonnée — l'exemple du cours",
    desc: "Trois objets lourds. Un seul des deux plus utiles tient avec un autre : le hasard réussit souvent, mais pas toujours.",
    objets: [
      { nom: "Tente", icone: "tent" },
      { nom: "Duvet", icone: "bed" },
      { nom: "Réchaud", icone: "flame" },
    ],
  },
  impossible_3: {
    titre: "Objectif hors de portée",
    desc: "Mêmes objets que l'exemple du cours, mais une utilité cible trop haute : aucune combinaison ne peut l'atteindre.",
    objets: [
      { nom: "Tente", icone: "tent" },
      { nom: "Duvet", icone: "bed" },
      { nom: "Réchaud", icone: "flame" },
    ],
  },
  qualite_6: {
    titre: "Un objet précieux et cinq petits",
    desc: "Un gros objet très utile et cinq petits objets. Miser sur le précieux change tout.",
  },
  compromis_10: {
    titre: "Beaucoup de choix, peu utiles",
    desc: "Les trois objets utiles de l'exemple du cours, noyés parmi sept objets presque sans intérêt.",
  },
};

const UNITE_POIDS = "kg";
const UNITE_VALEUR = "pts";
const REDUIT = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

// État courant
let INSTANCES = {};       // nom -> données instance
let courante = null;      // instance sélectionnée

// Raccourcis DOM
const $ = (id) => document.getElementById(id);

// --------------------------------------------------------------------------
// Utilitaires
// --------------------------------------------------------------------------

function svg(nom) {
  return `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"
    stroke-linecap="round" stroke-linejoin="round">${SVG[nom] || SVG.box}</svg>`;
}

function pause(ms) {
  return new Promise((r) => setTimeout(r, REDUIT ? 0 : ms));
}

function nomObjet(instance, i) {
  const scenario = SCENARIOS[instance.nom];
  if (scenario && scenario.objets && scenario.objets[i]) return scenario.objets[i].nom;
  if (instance.noms && instance.noms[i]) return instance.noms[i];
  return `Objet ${i + 1}`;
}

function iconeObjet(instance, i) {
  const scenario = SCENARIOS[instance.nom];
  if (scenario && scenario.objets && scenario.objets[i]) return scenario.objets[i].icone;
  return "box";
}

async function appelApi(route, corps) {
  const reponse = await fetch(route, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(corps),
  });
  const data = await reponse.json();
  if (!reponse.ok || data.erreur) throw new Error(data.erreur || "erreur serveur");
  return data;
}

function parametres() {
  return {
    instance: courante.nom,
    graine: parseInt($("input-graine").value, 10),
    budget: parseInt($("input-budget").value, 10),
    politique: $("select-politique").value,
    temperature: parseFloat($("input-temperature").value),
  };
}

function basculerBoutons(actifs) {
  ["btn-tentative", "btn-solveur", "btn-mesurer", "btn-courbe"].forEach((id) => {
    $(id).disabled = !actifs;
  });
}

// --------------------------------------------------------------------------
// Rendu de l'instance sélectionnée
// --------------------------------------------------------------------------

function afficherInstance(instance) {
  courante = instance;

  $("val-capacite").textContent = `${instance.capacite} ${UNITE_POIDS}`;
  $("val-cible").textContent = `${instance.cible} ${UNITE_VALEUR}`;
  $("val-nombre").textContent = instance.nombre_objets;

  const scenario = SCENARIOS[instance.nom];
  $("desc-scenario").textContent = scenario ? scenario.desc : (instance.famille
    ? `Instance « ${instance.famille} » de ${instance.nombre_objets} objets.`
    : `Instance de ${instance.nombre_objets} objets.`);

  const liste = $("liste-objets");
  liste.innerHTML = "";
  instance.objets.forEach(([poids, valeur], i) => {
    const li = document.createElement("li");
    li.className = "objet";
    li.dataset.index = i;
    li.innerHTML = `
      <span class="ico" aria-hidden="true">${svg(iconeObjet(instance, i))}</span>
      <span>
        <span class="objet-nom">${nomObjet(instance, i)}</span><br>
        <span class="objet-stats">${poids} ${UNITE_POIDS} · ${valeur} ${UNITE_VALEUR}</span>
      </span>`;
    liste.appendChild(li);
  });

  reinitialiserSac();
  $("carte-verdict").hidden = true;
  $("carte-taux").hidden = true;
}

function reinitialiserSac() {
  document.querySelectorAll(".objet").forEach((el) => {
    el.classList.remove("pris", "candidat", "exclu");
  });
  majJauges(0, 0);
  $("statut-tentative").textContent = "";
  $("statut-tentative").className = "statut";
}

function majJauges(poids, valeur) {
  const k = courante.capacite || 1;
  const v = courante.cible || 1;
  const pourcentPoids = Math.min(100, (poids / k) * 100);
  const pourcentValeur = Math.min(100, (valeur / v) * 100);

  const jp = $("jauge-poids");
  jp.style.width = pourcentPoids + "%";
  jp.classList.toggle("deborde", poids > k);
  $("jauge-poids-txt").textContent = `${poids} / ${courante.capacite} ${UNITE_POIDS}`;

  const ju = $("jauge-utilite");
  ju.style.width = pourcentValeur + "%";
  ju.classList.toggle("atteinte", valeur >= v);
  $("jauge-utilite-txt").textContent = `${valeur} / ${courante.cible} ${UNITE_VALEUR}`;
  $("jauge-cible").style.display = "none";
}

// --------------------------------------------------------------------------
// Action : une tentative animée
// --------------------------------------------------------------------------

async function lancerTentative() {
  basculerBoutons(false);
  reinitialiserSac();
  $("carte-verdict").hidden = true;
  $("carte-taux").hidden = true;

  try {
    const p = parametres();
    const trace = await appelApi("/api/tentative", p);

    $("statut-tentative").textContent = "Le sac se remplit…";

    for (const etape of trace.etapes) {
      // Mettre en avant les candidats admissibles.
      document.querySelectorAll(".objet").forEach((el) => {
        const idx = parseInt(el.dataset.index, 10);
        if (el.classList.contains("pris")) return;
        const estCandidat = etape.candidats.includes(idx);
        el.classList.toggle("candidat", estCandidat);
        el.classList.toggle("exclu", !estCandidat);
      });
      await pause(550);

      // Ajouter l'objet tiré au sac.
      const choisi = document.querySelector(`.objet[data-index="${etape.choisi}"]`);
      choisi.classList.remove("candidat", "exclu");
      choisi.classList.add("pris");
      majJauges(etape.poids_courant, etape.valeur_courante);
      await pause(450);
    }

    // Nettoyer les surbrillances de candidats.
    document.querySelectorAll(".objet").forEach((el) => el.classList.remove("candidat", "exclu"));

    if (trace.resultat === "temoin") {
      const t = trace.temoin;
      $("statut-tentative").className = "statut ok";
      $("statut-tentative").textContent =
        `Cible atteinte ! Témoin trouvé : ${t.poids} ${UNITE_POIDS} ≤ ${courante.capacite}, ` +
        `${t.valeur} ${UNITE_VALEUR} ≥ ${courante.cible}.`;
    } else {
      $("statut-tentative").className = "statut ko";
      $("statut-tentative").textContent =
        "Impasse : plus aucun objet n'entre dans le sac et la cible n'est pas atteinte. Cette tentative échoue.";
    }
  } catch (e) {
    $("statut-tentative").className = "statut ko";
    $("statut-tentative").textContent = "Erreur : " + e.message;
  } finally {
    basculerBoutons(true);
  }
}

// --------------------------------------------------------------------------
// Action : solveur à budget
// --------------------------------------------------------------------------

async function lancerSolveur() {
  basculerBoutons(false);
  reinitialiserSac();
  $("carte-taux").hidden = true;
  try {
    const res = await appelApi("/api/solveur", parametres());

    const carte = $("carte-verdict");
    const box = $("verdict-contenu");
    carte.hidden = false;

    if (res.reponse === "OUI") {
      const t = res.temoin;
      // Refléter le témoin dans le sac.
      t.indices.forEach((i) => {
        document.querySelector(`.objet[data-index="${i}"]`).classList.add("pris");
      });
      majJauges(t.poids, t.valeur);
      const noms = t.noms.length ? t.noms.join(", ") : t.indices.join(", ");
      box.innerHTML = `
        <div class="verdict-oui">${svg("star")} OUI</div>
        <p class="detail-ligne">Stratégie : <strong>${res.reglage}</strong></p>
        <p class="detail-ligne">Solution trouvée en <strong>${res.tentatives_faites}</strong> tentative(s) sur un budget de ${res.budget}.</p>
        <p class="detail-ligne">Objets emportés : <strong>${noms}</strong></p>
        <p class="detail-ligne">Poids ${t.poids} ${UNITE_POIDS} ≤ ${courante.capacite} · Utilité ${t.valeur} ${UNITE_VALEUR} ≥ ${courante.cible}</p>`;
    } else {
      box.innerHTML = `
        <div class="verdict-inconnu">INCONNU</div>
        <p class="detail-ligne">Stratégie : <strong>${res.reglage}</strong></p>
        <p class="detail-ligne">Aucun témoin trouvé après <strong>${res.tentatives_faites}</strong> tentatives.</p>
        <p class="muted">Avec une recherche au hasard et un budget fini, cela ne prouve pas qu'aucune solution n'existe : on sait seulement qu'on n'en a pas trouvé ici.</p>`;
      $("statut-tentative").className = "statut ko";
      $("statut-tentative").textContent = "Budget épuisé sans trouver de solution.";
    }
  } catch (e) {
    $("verdict-contenu").innerHTML = `<p class="statut ko">Erreur : ${e.message}</p>`;
    $("carte-verdict").hidden = false;
  } finally {
    basculerBoutons(true);
  }
}

// --------------------------------------------------------------------------
// Action : mesurer le taux sur les 3 graines de référence
// --------------------------------------------------------------------------

async function lancerMesure() {
  basculerBoutons(false);
  $("carte-verdict").hidden = true;
  try {
    const p = parametres();
    const res = await appelApi("/api/mesurer", { instance: p.instance, nb_tentatives: p.budget, politique: p.politique, temperature: p.temperature });

    const lignes = res.lignes.map((l) => `
      <tr>
        <td>${l.graine}</td>
        <td>${l.nb_tentatives}</td>
        <td>${l.succes}</td>
        <td>${(l.taux * 100).toFixed(1)} %</td>
        <td style="width:30%"><div class="barre-taux-piste"><div class="barre-taux" style="width:${(l.taux * 100).toFixed(1)}%"></div></div></td>
      </tr>`).join("");

    $("taux-contenu").innerHTML = `
      <p class="muted">Stratégie <strong>${res.reglage}</strong> · ${res.total_tentatives} tentatives au total (graines 101, 202, 303).</p>
      <table class="table-taux">
        <thead><tr><th>Graine</th><th>Tentatives</th><th>Succès</th><th>Taux</th><th></th></tr></thead>
        <tbody>
          ${lignes}
          <tr class="ligne-total"><td>Total</td><td>${res.total_tentatives}</td><td>${res.total_succes}</td><td>${(res.taux_global * 100).toFixed(1)} %</td><td></td></tr>
        </tbody>
      </table>
      <p style="margin-top:16px">Taux global : <span class="taux-grand">${(res.taux_global * 100).toFixed(1)} %</span></p>`;
    $("carte-taux").hidden = false;
  } catch (e) {
    $("taux-contenu").innerHTML = `<p class="statut ko">Erreur : ${e.message}</p>`;
    $("carte-taux").hidden = false;
  } finally {
    basculerBoutons(true);
  }
}

// --------------------------------------------------------------------------
// Action : courbe du taux en fonction de la température (Partie 3)
// --------------------------------------------------------------------------

async function lancerCourbe() {
  basculerBoutons(false);
  const carte = $("carte-courbe");
  const box = $("courbe-contenu");
  box.innerHTML = `<p class="muted">Balayage des réglages en cours…</p>`;
  carte.hidden = false;
  try {
    const budget = parseInt($("input-budget").value, 10);
    const res = await appelApi("/api/courbe", { instance: courante.nom, nb_tentatives: budget });

    const lignes = res.tableau.map((r) => {
      const estMeilleur = r.reglage === res.meilleur;
      return `<tr class="${estMeilleur ? "ligne-total" : ""}">
        <td>${r.reglage}${estMeilleur ? " ★" : ""}</td>
        <td>${r.succes}/${r.tentatives}</td>
        <td>${(r.taux * 100).toFixed(1)} %</td></tr>`;
    }).join("");

    box.innerHTML = `
      <div class="cadre-courbe">${res.svg}</div>
      <table class="table-taux">
        <thead><tr><th>Réglage</th><th>Succès</th><th>Taux</th></tr></thead>
        <tbody>${lignes}</tbody>
      </table>
      <p style="margin-top:12px">Meilleur réglage essayé : <strong>${res.meilleur}</strong>.</p>`;
  } catch (e) {
    box.innerHTML = `<p class="statut ko">Erreur : ${e.message}</p>`;
  } finally {
    basculerBoutons(true);
  }
}

// --------------------------------------------------------------------------
// Initialisation
// --------------------------------------------------------------------------

async function init() {
  try {
    const reponse = await fetch("/api/instances");
    const data = await reponse.json();
    const select = $("select-instance");

    data.instances.forEach((inst) => {
      INSTANCES[inst.nom] = inst;
      const option = document.createElement("option");
      option.value = inst.nom;
      const scenario = SCENARIOS[inst.nom];
      option.textContent = scenario ? `${scenario.titre} (${inst.nom})` : `${inst.nom} — ${inst.nombre_objets} objets`;
      select.appendChild(option);
    });

    select.addEventListener("change", () => afficherInstance(INSTANCES[select.value]));
    afficherInstance(data.instances[0]);
  } catch (e) {
    $("desc-scenario").textContent = "Impossible de charger les instances : " + e.message;
  }

  const selectPolitique = $("select-politique");
  selectPolitique.addEventListener("change", () => {
    $("bloc-temperature").hidden = selectPolitique.value !== "softmax";
  });

  $("btn-tentative").addEventListener("click", lancerTentative);
  $("btn-solveur").addEventListener("click", lancerSolveur);
  $("btn-mesurer").addEventListener("click", lancerMesure);
  $("btn-courbe").addEventListener("click", lancerCourbe);
}

document.addEventListener("DOMContentLoaded", init);
