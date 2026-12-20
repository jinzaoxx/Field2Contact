"use strict";
const reduced = matchMedia("(prefers-reduced-motion: reduce)");
const allVideos = Array.from(document.querySelectorAll("video"));
const controls = Array.from(document.querySelectorAll(".choices button"));
const options = document.getElementById("cases");
const player = document.getElementById("player");
const library = JSON.parse(document.getElementById("library").textContent);

function pressOne(buttons, selected) {
  buttons.forEach(button => button.setAttribute("aria-pressed", String(button === selected)));
}

const phases = document.querySelectorAll("[data-phase]");
const phaseNames = { grasp: "at closure", carry: "during transfer", place: "after release" };
const note = document.getElementById("teaser-note");
const measurements = {
  grasp: {
    values: [12.98, 13.70], unit: " mm", scale: 20, label: "from proposal",
    intro: "The same proposal allows two nearby grasps.",
    detail: "The closest pair of contact points is at site 2. The decoder favors site 3, slightly farther from the proposal."
  },
  carry: {
    values: [25.13, 13.01], unit: "%", scale: 30, label: "peak compression",
    intro: note.firstElementChild.textContent, detail: note.lastChild.textContent.trim()
  },
  place: {
    values: [5.20, 7.99], unit: " mm", scale: 50, label: "from target",
    intro: "Both grasps land inside the target.",
    detail: "The mark shows the 25 mm placement tolerance. The first grasp misses the gentle delivery criterion because it squeezed too hard during the carry."
  }
};
phases.forEach(button => button.addEventListener("click", () => {
  pressOne(phases, button);
  const phase = button.dataset.phase;
  const pair = document.querySelector(".pair");
  pair.dataset.moment = phase;
  const { values, unit, scale, label, intro, detail } = measurements[phase];
  const title = document.createElement("strong");
  title.textContent = intro;
  note.replaceChildren(title, " " + detail);
  pair.querySelectorAll(".sample").forEach((sample, i) => {
    const value = document.createElement("b");
    value.textContent = values[i].toFixed(2) + unit;
    sample.querySelector(".legend").replaceChildren(value, " " + label);
    sample.querySelector(".meter span").style.setProperty("--value", 100 * values[i] / scale + "%");
  });
  pair.querySelectorAll("img").forEach((img, i) => {
    img.src = "figures/projection-" + (i ? "right" : "left") + "-" + phase + ".jpg";
    img.alt = "Star fruit trial at site " + (i + 2) + ", " + phaseNames[phase] + ".";
  });
}));

const ratios = document.querySelectorAll("[data-ratio]");
const resultText = document.getElementById("result-text");
const highContrast = resultText.textContent;
ratios.forEach(button => button.addEventListener("click", () => {
  pressOne(ratios, button);
  ratios.forEach(item => {
    document.getElementById("ratio-" + item.dataset.ratio).hidden = item !== button;
  });
  resultText.textContent = button.dataset.ratio === "10" ? highContrast :
    "At 4:1 stiffness contrast, using all five scores leaves DP3 carriage unchanged and lowers ACT carriage. Both adapters deliver fewer objects.";
}));

const replay = document.getElementById("replay");
let activeReplay;
document.querySelectorAll("[data-replay]").forEach(link => link.addEventListener("click", event => {
  if (!replay.showModal || event.ctrlKey || event.metaKey || event.shiftKey) return;
  event.preventDefault();
  const original = document.getElementById(link.dataset.replay).querySelector("video");
  activeReplay = original.cloneNode();
  document.getElementById("film-title").textContent = original.getAttribute("aria-label");
  replay.append(activeReplay);
  allVideos.forEach(v => v.pause());
  replay.showModal();
  activeReplay.play().catch(() => {});
}));
replay.querySelector("button").addEventListener("click", () => replay.close());
replay.addEventListener("close", () => {
  activeReplay.pause();
  activeReplay.remove();
});
allVideos.forEach(video => video.addEventListener("play", () => {
  allVideos.forEach(v => { if (v !== video) v.pause(); });
}));
for (const link of document.querySelectorAll(".choices button, .triptych a")) {
  const video = link.querySelector("video");
  function preview() {
    if (reduced.matches || navigator.connection?.saveData) return;
    if (allVideos.every(v => v.paused)) video.play().catch(() => {});
  }
  link.addEventListener("pointerenter", e => { if (e.pointerType === "mouse") preview(); });
  link.addEventListener("focus", () => { if (link.matches(":focus-visible")) preview(); });
  for (const event of ["pointerleave", "blur", "click"]) link.addEventListener(event, () => video.pause());
}

// Each recording already contains the two synchronised views. Keep the same
// instant when switching the support, even if the user has paused to compare.
for (const study of document.querySelectorAll(".comparison")) {
  const buttons = study.querySelectorAll("button");
  buttons.forEach(button => button.addEventListener("click", () => {
    const before = study.querySelector("figure:not([hidden])");
    const after = document.getElementById(button.getAttribute("aria-controls"));
    if (before === after) return;
    const previous = before.querySelector("video"), next = after.querySelector("video");
    const resume = !previous.paused;
    const instant = study.closest("#point") && !previous.ended ? previous.currentTime : 0;
    previous.pause();
    before.hidden = true;
    after.hidden = false;
    pressOne(buttons, button);
    if (instant || next.currentTime) next.currentTime = instant;
    if (instant && !next.readyState) next.preload = "auto";
    if (resume) next.play().catch(() => {});
  }));
}

function loadFilm(id, play) {
  const clip = library.find(f => f.id === id);
  if (!clip) return;
  pressOne(controls, controls.find(button => button.dataset.task === clip.task));
  options.replaceChildren(...library.filter(f => f.task === clip.task)
    .map(f => new Option(f.label, f.id, false, f.id === id)));
  player.pause();
  player.poster = "films/tasks/" + id + ".jpg";
  player.src = "films/tasks/" + id + ".mp4";
  player.setAttribute("aria-label", clip.label);
  document.getElementById("download").href = player.src;
  const lead = document.createElement("strong");
  lead.textContent = clip.headline + " ";
  document.getElementById("caption").replaceChildren(lead, clip.caption);
  if (play) player.play().catch(() => {});
}
function switchFilm(id, play) {
  history.replaceState(null, "", "#trial-" + id);
  loadFilm(id, play && !reduced.matches);
}
options.addEventListener("change", () => switchFilm(options.value, true));
document.querySelectorAll("[data-task]").forEach(item => item.addEventListener("click", event => {
  event.preventDefault();
  switchFilm(library.find(f => f.task === item.dataset.task).id, true);
}));
for (const details of document.querySelectorAll("details")) {
  details.addEventListener("toggle", () => {
    if (!details.open) details.querySelectorAll("video").forEach(v => v.pause());
  });
}
function deepLink() {
  const id = location.hash.slice(1);
  const aliases = {"main-demos":"household", appendix:"films"};
  let target = document.getElementById(id);
  if (id.startsWith("trial-") && library.some(f => f.id === id.slice(6))) {
    loadFilm(id.slice(6), false);
    target = document.getElementById("trials");
  } else if (Object.hasOwn(aliases, id)) {
    target = document.getElementById(aliases[id]);
  } else if (!target?.closest("details") && !target?.closest(".comparison")) {
    return;
  }
  if (target.matches(".comparison figure")) {
    document.querySelector('button[aria-controls="' + target.id + '"]').click();
    target = target.closest(".comparison");
  }
  for (let parent = target; parent; parent = parent.parentElement) {
    if (parent.matches("details")) parent.open = true;
  }
  target.scrollIntoView({behavior:"instant"});
}
loadFilm(library[0].id, false);
deepLink();
window.addEventListener("hashchange", deepLink);
