(() => {
  "use strict";

  // ---------------------------------------------------------------------------
  // Config: everything shown on the page lives here.
  // ---------------------------------------------------------------------------
  const DATA = {
    user: "nightowl_042",
    city: "Tulsa",
    minutes: 48213,
    minutesPct: "97%",
    topGenre: "Boom Bap Revival",
    genres: ["Boom Bap Revival", "Synthwave", "French House", "Lo-fi Soul", "Beach Pop"],
    artistPct: "0.5%",
    persona: "The Night Shift Curator",
    personaCode: "NSCX",
    personaBlurb: "You do your best listening after midnight, and once a track gets its hooks in you, you don't let go.",
    traits: ["Repeat offender", "After-hours", "Deep cuts", "Loyal"],
    songs: [
      { title: "Concrete Sunrise", artist: "MC Bricklayer",  src: "audio/t3.mp3", plays: 1337, art: ["#c8f135", "#19d3c5", "#0b0b0f", 0] },
      { title: "Neon Mileage",     artist: "Chrome Horizon", src: "audio/t1.mp3", plays: 412,  art: ["#ff4fa3", "#6b2cff", "#ffd23f", 1] },
      { title: "Runway at 3AM",    artist: "Maison Kick",    src: "audio/t4.mp3", plays: 389,  art: ["#0b0b0f", "#f7f3ea", "#ff4fa3", 2] },
      { title: "Golden Hour Haze", artist: "Velvet Lantern", src: "audio/t2.mp3", plays: 301,  art: ["#ffd23f", "#ff7a1a", "#6b2cff", 3] },
      { title: "Sunburn Season",   artist: "The Tidepools",  src: "audio/t5.mp3", plays: 254,  art: ["#19d3c5", "#2a5bff", "#ffd23f", 4] },
    ],
  };
  DATA.topArtist = DATA.songs[0].artist;
  DATA.artists = DATA.songs.map(s => s.artist);

  // Which song plays while each panel is showing (index into DATA.songs).
  // null = silence, "keep" = leave whatever is playing alone.
  const PANEL_AUDIO = [null, 1, 2, 0, 0, "keep", 3, 4];

  // ---------------------------------------------------------------------------
  // Generated album art
  // ---------------------------------------------------------------------------
  function artSVG([a, b, c, style]) {
    const shapes = [
      `<circle cx="70" cy="70" r="46" fill="${b}"/><rect x="0" y="78" width="100" height="22" fill="${c}"/><circle cx="70" cy="70" r="18" fill="${a}"/>`,
      `<polygon points="0,100 50,30 100,100" fill="${b}"/><polygon points="20,100 50,58 80,100" fill="${c}"/><circle cx="50" cy="22" r="10" fill="${c}"/>`,
      `<rect x="14" y="14" width="72" height="72" fill="${b}"/><rect x="30" y="30" width="40" height="40" fill="${c}" transform="rotate(45 50 50)"/>`,
      `<circle cx="50" cy="110" r="70" fill="${b}"/><circle cx="50" cy="110" r="48" fill="${c}"/><circle cx="50" cy="110" r="26" fill="${a}"/>`,
      `<path d="M0 60 Q25 40 50 60 T100 60 V100 H0Z" fill="${b}"/><path d="M0 75 Q25 55 50 75 T100 75 V100 H0Z" fill="${c}"/><circle cx="76" cy="26" r="12" fill="${c}"/>`,
    ][style % 5];
    return `<svg viewBox="0 0 100 100" preserveAspectRatio="xMidYMid slice" width="100%" height="100%"><rect width="100" height="100" fill="${a}"/>${shapes}</svg>`;
  }
  const setArt = (el, song) => { el.innerHTML = artSVG(song.art); };

  // ---------------------------------------------------------------------------
  // Populate DOM
  // ---------------------------------------------------------------------------
  const $ = id => document.getElementById(id);
  const fmt = n => n.toLocaleString("en-US");

  document.querySelectorAll("[data-bind]").forEach(el => {
    el.textContent = DATA[el.dataset.bind];
  });

  $("genres").innerHTML = DATA.genres.slice(1).map(g => `<li>${g}</li>`).join("");
  $("artists").innerHTML = DATA.artists.slice(1, 5).map(a => `<li>${a}</li>`).join("");
  $("traits").innerHTML = DATA.traits.map(t => `<span>${t}</span>`).join("");

  const top = DATA.songs[0];
  setArt($("artistArt"), top);
  setArt($("topCover"), top);
  setArt($("cardCover"), top);
  $("topTitle").textContent = top.title;
  $("topArtist").textContent = top.artist;
  $("topPlays").textContent = fmt(top.plays);

  $("cardArtists").innerHTML = DATA.artists.map(a => `<li>${a}</li>`).join("");
  $("cardSongs").innerHTML = DATA.songs.map(s => `<li>${s.title}</li>`).join("");
  $("cardMinutes").textContent = fmt(DATA.minutes);

  const PLAY_ICON = '<svg viewBox="0 0 24 24"><path fill="currentColor" d="M7 4v16l13-8z"/></svg>';
  const PAUSE_ICON = '<svg viewBox="0 0 24 24"><path fill="currentColor" d="M6 4h4v16H6zM14 4h4v16h-4z"/></svg>';

  $("tracks").innerHTML = DATA.songs.map((s, i) => `
    <li class="track" data-i="${i}">
      <span class="rank">${i + 1}</span>
      <div class="cover"></div>
      <div class="meta">
        <div class="t">${s.title}</div>
        <div class="a">${s.artist}</div>
        <div class="plays">${fmt(s.plays)} plays</div>
      </div>
      <button class="play" aria-label="Play ${s.title}">${PLAY_ICON}</button>
    </li>`).join("");
  document.querySelectorAll(".track").forEach(li => setArt(li.querySelector(".cover"), DATA.songs[li.dataset.i]));

  // ---------------------------------------------------------------------------
  // Audio
  // ---------------------------------------------------------------------------
  const player = $("player");
  let current = null;   // index of loaded song
  let unlocked = false; // browsers need a user gesture before audio.play()
  player.volume = 0.8;

  function playSong(i, { restart = false } = {}) {
    if (!unlocked) return;
    if (current !== i) {
      current = i;
      player.src = DATA.songs[i].src;
    } else if (restart) {
      player.currentTime = 0;
    }
    player.play().catch(() => {});
  }
  function stopAudio() { player.pause(); }

  function syncPlayingUI() {
    const playing = !player.paused;
    document.querySelectorAll(".track").forEach(li => {
      const on = playing && Number(li.dataset.i) === current;
      li.classList.toggle("playing", on);
      li.querySelector(".play").innerHTML = on ? PAUSE_ICON : PLAY_ICON;
    });
    document.querySelector(".p-song").classList.toggle("playing", playing && current === 0);
  }
  ["play", "pause", "ended", "emptied"].forEach(ev => player.addEventListener(ev, syncPlayingUI));

  $("tracks").addEventListener("click", e => {
    const btn = e.target.closest(".play");
    if (!btn) return;
    e.stopPropagation();
    unlocked = true;
    const i = Number(btn.closest(".track").dataset.i);
    if (current === i && !player.paused) player.pause();
    else playSong(i);
  });

  $("mute").addEventListener("click", e => {
    e.stopPropagation();
    player.muted = !player.muted;
    $("mute").classList.toggle("off", player.muted);
  });

  // ---------------------------------------------------------------------------
  // Story navigation
  // ---------------------------------------------------------------------------
  const story = $("story");
  const panels = [...document.querySelectorAll(".panel")];
  const progress = $("progress");
  progress.innerHTML = panels.map(() => "<span></span>").join("");
  const bars = [...progress.children];
  let idx = 0;

  function countUp(el, target) {
    const t0 = performance.now(), dur = 1600;
    const step = now => {
      const p = Math.min(1, (now - t0) / dur);
      el.textContent = fmt(Math.round(target * (1 - Math.pow(1 - p, 3))));
      if (p < 1 && panels[idx].contains(el)) requestAnimationFrame(step);
      else if (p >= 1) el.textContent = fmt(target);
    };
    requestAnimationFrame(step);
  }

  function show(n) {
    n = Math.max(0, Math.min(panels.length - 1, n));
    idx = n;
    panels.forEach((p, i) => p.classList.toggle("active", i === n));
    bars.forEach((b, i) => {
      b.classList.toggle("done", i < n);
      b.classList.toggle("active", i === n);
    });
    story.classList.toggle("at-start", n === 0);

    if (n === 1) countUp($("minutes"), DATA.minutes);

    const a = PANEL_AUDIO[n];
    if (a === null) stopAudio();
    else if (a !== "keep") playSong(a, { restart: n === 4 && current !== 0 });
  }

  const next = () => show(idx + 1);
  const prev = () => show(idx - 1);

  $("start").addEventListener("click", e => {
    e.stopPropagation();
    unlocked = true;
    next();
  });
  $("replay").addEventListener("click", e => {
    e.stopPropagation();
    show(0);
  });

  $("panels").addEventListener("click", e => {
    if (idx === 0 || e.target.closest("button")) return;
    const r = story.getBoundingClientRect();
    unlocked = true;
    if (e.clientX - r.left < r.width * 0.3) prev();
    else next();
  });

  document.addEventListener("keydown", e => {
    if (e.key === "ArrowRight" || e.key === " ") { e.preventDefault(); unlocked = true; next(); }
    else if (e.key === "ArrowLeft") { e.preventDefault(); prev(); }
  });

  show(0);
})();
