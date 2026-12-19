"use strict";
const reels = Array.from(document.querySelectorAll(".triptych video"));
const pause = document.querySelector("#motion");
const options = document.querySelector("#cases");
const player = document.querySelector("#player");
const allVideos = Array.from(document.querySelectorAll("video"));
const controls = Array.from(document.querySelectorAll(".choices button"));
const library = JSON.parse(document.getElementById("library").textContent);
let stop = matchMedia("(prefers-reduced-motion: reduce)").matches || Boolean(navigator.connection?.saveData);
let visible = true;
function preview() {
  pause.dataset.paused = String(stop);
  pause.title = stop ? "Play previews" : "Pause previews";
  pause.setAttribute("aria-label", pause.title);
  const active = allVideos.some(v => !reels.includes(v) && !v.paused);
  for (const v of reels) {
    if (stop || active || !visible || document.hidden) v.pause();
    else v.play().catch(() => {});
  }
}
pause.addEventListener("click", () => {
  stop = !stop;
  if (!stop) allVideos.forEach(v => { if (!reels.includes(v)) v.pause(); });
  preview();
});
if ("IntersectionObserver" in window) {
  new IntersectionObserver(([entry]) => {
    visible = entry.isIntersecting;
    preview();
  }).observe(document.querySelector(".triptych"));
}
document.addEventListener("visibilitychange", preview);
for (const video of allVideos.filter(v => !reels.includes(v))) {
  video.addEventListener("play", () => {
    allVideos.forEach(v => { if (v !== video) v.pause(); });
  });
  video.addEventListener("pause", preview);
}
function loadFilm(id, play) {
  const clip = library.find(f => f.id === id);
  if (!clip) return;
  for (const button of controls) {
    button.setAttribute("aria-pressed", String(button.dataset.task === clip.task));
  }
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
  loadFilm(id, play && !matchMedia("(prefers-reduced-motion: reduce)").matches);
}
options.addEventListener("change", () => switchFilm(options.value, true));
document.querySelectorAll("[data-task]").forEach(item => item.addEventListener("click", event => {
  event.preventDefault();
  switchFilm(library.find(f => f.task === item.dataset.task).id, true);
  if (item.tagName === "A") document.getElementById("trials").scrollIntoView();
}));
for (const details of document.querySelectorAll("details")) {
  details.addEventListener("toggle", () => {
    if (!details.open) details.querySelectorAll("video").forEach(v => v.pause());
  });
}
function deepLink() {
  const id = location.hash.slice(1);
  if (id.startsWith("trial-") && library.some(f => f.id === id.slice(6))) {
    loadFilm(id.slice(6), false);
    document.getElementById("trials").scrollIntoView({behavior:"instant"});
    return;
  }
  const target = document.getElementById(id);
  const section = target?.closest("details");
  if (section) {
    section.open = true;
    target.scrollIntoView({behavior:"instant"});
  }
}
loadFilm(library[0].id, false);
deepLink();
window.addEventListener("hashchange", deepLink);
preview();
