"use strict";
const cover = document.querySelector("#cover");
const play = document.querySelector("#play");
const filters = document.querySelector("#filters");
const films = [...document.querySelectorAll("article video")];
let manualPause = matchMedia("(prefers-reduced-motion: reduce)").matches;
play.hidden = filters.hidden = false;
const sync = () => {
  play.textContent = cover.paused ? "Play cover" : "Pause cover";
};
cover.addEventListener("play", sync);
cover.addEventListener("pause", sync);
play.addEventListener("click", () => {
  manualPause = !cover.paused;
  if (manualPause) cover.pause();
  else cover.play().catch(sync);
});
films.forEach(v => v.addEventListener("play", () => {
  cover.pause();
  films.forEach(other => { if (other !== v) other.pause(); });
}));
if ("IntersectionObserver" in window) {
  new IntersectionObserver(([entry]) => {
    if (!entry.isIntersecting) cover.pause();
    else if (!manualPause && !films.some(v => !v.paused)) cover.play().catch(sync);
  }, {threshold: 0.35}).observe(cover);
} else if (!manualPause) cover.play().catch(sync);
filters.addEventListener("click", event => {
  const button = event.target.closest("button");
  if (!button) return;
  filters.querySelectorAll("button").forEach(b => b.setAttribute("aria-pressed", String(b === button)));
  document.querySelectorAll(".group").forEach(group => {
    group.hidden = button.dataset.set !== "all" && button.dataset.set !== group.dataset.kind;
    if (group.hidden) group.querySelectorAll("video").forEach(v => v.pause());
  });
});
