(() => {
  "use strict";
  const $ = id => document.getElementById(id);
  const root = $("household"), screen = $("screen"), selector = $("episode");
  const groups = window.householdCases;
  const cases = groups.flatMap(g => g.items);
  const strip = root.querySelector(".objects");
  const cameras = [...root.querySelectorAll("[data-camera]")];
  const play = $("play-both"), seek = $("seek-both");
  const autoplay = !matchMedia("(prefers-reduced-motion: reduce)").matches && !navigator.connection?.saveData;
  let current, videos = [], camera = "close", running = false, active = false, resume = autoplay;
  let pending = 0, revision = 0, frame = 0, scrubbing = false, prior;
  const duration = () => Math.max(0, ...videos.map(v => v.duration || 0));
  const time = () => Math.max(0, ...videos.map(v => v.currentTime));
  function progress() {
    const t = time(), length = duration();
    if (!scrubbing) seek.value = length ? Math.round(t * 1000 / length) : 0;
    $("elapsed").textContent = length ? t.toFixed(1) + " / " + length.toFixed(1) + " s" : "0.0 s";
  }
  function pause() {
    running = false;
    cancelAnimationFrame(frame);
    videos.forEach(v => v.pause());
    play.textContent = "Play";
    play.setAttribute("aria-label","Play comparison");
  }
  function seekTo(t) {
    videos.forEach(v => { if (v.readyState) v.currentTime = Math.min(t, v.duration); });
    progress();
  }
  function step() {
    if (!running) return;
    const live = videos.filter(v => !v.ended);
    if (live.length === 0) { seekTo(0); start(); return; }
    const ref = live[0];
    // Synchronize elapsed simulation time. A shorter recording holds its last frame.
    live.slice(1).forEach(v => {
      if (!v.seeking && Math.abs(v.currentTime - ref.currentTime) > .12) v.currentTime = ref.currentTime;
    });
    progress();
    frame = requestAnimationFrame(step);
  }
  function start() {
    if (videos.some(v => v.readyState < 1)) { resume = true; return; }
    if (videos.every(v => v.ended)) seekTo(0);
    const version = revision;
    running = true;
    play.textContent = "Pause";
    play.setAttribute("aria-label","Pause comparison");
    for (const v of document.querySelectorAll("video")) if (!root.contains(v)) v.pause();
    videos.filter(v => !v.ended).forEach(v => v.play().catch(() => {
      if (version === revision && !scrubbing && v.paused) pause();
    }));
    cancelAnimationFrame(frame);
    frame = requestAnimationFrame(step);
  }
  function toggle() {
    resume = !running;
    if (running) pause(); else start();
  }
  function showFilm(item) {
    const fig = document.createElement("figure"), v = document.createElement("video");
    const label = document.createElement("figcaption");
    const link = document.createElement("a"), metric = document.createElement("span");
    const path = "household/" + item[0] + (current.fixed ? "" : "-" + camera);
    if (current.clips.length === 1) fig.className = "single";
    v.muted = true; v.playsInline = true; v.preload = "auto";
    v.poster = path + ".jpg"; v.src = path + ".mp4";
    v.setAttribute("aria-label",item[1] + ", " + item[2]);
    v.addEventListener("click",toggle);
    const version = revision;
    v.addEventListener("loadedmetadata",() => {
      if (version !== revision || videos.some(x => !x.readyState)) return;
      if (videos.length === 1) fig.style.setProperty("--aspect",v.videoWidth + "/" + v.videoHeight);
      seekTo(pending);
      if (active && resume) start();
    });
    v.addEventListener("error",() => {
      if (version !== revision) return;
      pause(); metric.textContent = "Open video ↗";
    });
    link.href = v.src; link.textContent = item[1] + " ↗";
    link.title = "Open full recording"; metric.textContent = item[2];
    label.className = "film-label";
    label.append(link, metric); fig.append(v,label); screen.append(fig);
    return v;
  }
  function load(t = 0) {
    revision++; pause(); pending = t;
    videos.forEach(v => { v.removeAttribute("src"); v.load(); });
    screen.replaceChildren();
    root.querySelector(".camera").hidden = !!current.fixed;
    cameras.forEach(b => b.setAttribute("aria-pressed",b.dataset.camera === camera));
    videos = current.clips.map(showFilm);
    progress();
  }
  function select(c, update = true) {
    current = c;
    const group = groups.find(g => g.items.includes(c));
    [...strip.children].forEach((b,i) => {
      const yes = group === groups[i];
      b.setAttribute("aria-pressed",yes);
      if (yes && strip.scrollWidth > strip.clientWidth)
        strip.scrollLeft = b.offsetLeft - strip.offsetLeft + b.offsetWidth/2 - strip.clientWidth/2;
    });
    selector.value = c.id;
    $("question").textContent = c.question;
    $("finding").textContent = c.text;
    $("conditions").textContent = c.meta;
    $("protocol").href = "https://github.com/jinzaoxx/Field2Contact/tree/main/household/" + c.source;
    if (update) history.replaceState(null,"","#case-" + c.id);
    resume = update || autoplay; load();
  }
  groups.forEach(g => {
    const button = document.createElement("button"), img = document.createElement("img");
    img.src = "household/" + g.poster + ".jpg"; img.alt = "";
    button.append(img,document.createTextNode(g.name));
    button.addEventListener("click",() => select(g.items[0]));
    strip.append(button);
    const section = document.createElement("optgroup"); section.label = g.name;
    g.items.forEach(c => section.append(new Option(c.name,c.id)));
    selector.append(section);
  });
  selector.addEventListener("change",() => select(cases.find(c => c.id === selector.value)));
  const cycle = d => select(cases[(cases.indexOf(current)+d+cases.length)%cases.length]);
  $("next").onclick = () => cycle(1); $("previous").onclick = () => cycle(-1);
  cameras.forEach(b => b.addEventListener("click",() => {
    if (camera === b.dataset.camera) return;
    camera = b.dataset.camera; resume = running; load(time());
  }));
  play.addEventListener("click",toggle);
  seek.addEventListener("input",() => {
    if (!scrubbing) { prior = running; scrubbing = true; pause(); }
    seekTo(duration() * Number(seek.value) / 1000);
  });
  seek.addEventListener("change",() => { scrubbing = false; if (prior) start(); });
  if (!root.requestFullscreen) $("expand").hidden = true;
  $("expand").onclick = () => document.fullscreenElement ? document.exitFullscreen() : root.requestFullscreen();
  document.addEventListener("play", e => {
    if (!root.contains(e.target) && e.target instanceof HTMLVideoElement) { resume = false; pause(); }
  },true);
  new IntersectionObserver(entries => {
    active = entries[0].isIntersecting;
    if (!active) pause(); else if (resume && current) start();
  }, {threshold:.1}).observe(screen);
  document.addEventListener("visibilitychange",() => {
    if (document.hidden) pause(); else if (active && resume) start();
  });
  function openLink() {
    const c = cases.find(c => location.hash === "#case-" + c.id);
    if (c) { select(c,false); root.scrollIntoView({behavior:"instant"}); }
    else if (!current) select(cases.find(c => c.id === "marker3") ?? cases[0],false);
  }
  openLink(); window.addEventListener("hashchange",openLink);
})();
