(() => {
  const studio = document.querySelector("[data-process-studio]");
  if (!studio) return;

  const choices = [...studio.querySelectorAll("[data-process-step]")];
  const scenes = [...studio.querySelectorAll("[data-process-scene]")];
  const captions = [...studio.querySelectorAll("[data-process-caption]")];
  const playback = studio.querySelector("[data-process-playback]");
  const preview = studio.querySelector(".process-preview");
  const label = playback.querySelector("[data-playback-label]");
  const motion = window.matchMedia("(prefers-reduced-motion: reduce)");
  const duration = 6500;
  let current = 0;
  let paused = false;
  let timer;

  studio.style.setProperty("--process-duration", `${duration}ms`);

  function updatePlayback() {
    window.clearTimeout(timer);
    const bounds = preview.getBoundingClientRect();
    const inView = bounds.bottom > 0 && bounds.top < window.innerHeight && bounds.right > 0 && bounds.left < window.innerWidth;
    const playing = inView && !paused && !motion.matches && !document.hidden;
    studio.classList.toggle("is-playing", playing);
    playback.hidden = motion.matches;
    playback.setAttribute("aria-label", paused ? "Play design process animation" : "Pause design process animation");
    playback.classList.toggle("is-paused", paused);
    label.textContent = paused ? "Play" : "Pause";
    if (playing) timer = window.setTimeout(() => select((current + 1) % choices.length), duration);
  }

  function select(index) {
    current = index;
    choices.forEach((choice, i) => {
      choice.classList.toggle("is-active", i === current);
      choice.setAttribute("aria-pressed", String(i === current));
    });
    scenes.forEach((scene, i) => { scene.hidden = i !== current; });
    captions.forEach((caption, i) => { caption.hidden = i !== current; });
    updatePlayback();
  }

  choices.forEach((choice, index) => {
    choice.addEventListener("click", () => {
      paused = true;
      select(index);
    });
    choice.addEventListener("keydown", (event) => {
      const keys = ["ArrowDown", "ArrowRight", "ArrowUp", "ArrowLeft", "Home", "End"];
      if (!keys.includes(event.key)) return;
      event.preventDefault();
      let next = index;
      if (event.key === "Home") next = 0;
      else if (event.key === "End") next = choices.length - 1;
      else next = (index + (["ArrowDown", "ArrowRight"].includes(event.key) ? 1 : -1) + choices.length) % choices.length;
      paused = true;
      select(next);
      choices[next].focus();
    });
  });

  playback.addEventListener("click", () => {
    paused = !paused;
    updatePlayback();
  });

  if ("IntersectionObserver" in window) {
    new IntersectionObserver(updatePlayback, { threshold: [0, 0.25] }).observe(preview);
  }

  window.addEventListener("resize", updatePlayback);
  document.addEventListener("visibilitychange", updatePlayback);
  if (motion.addEventListener) motion.addEventListener("change", updatePlayback);
  else if (motion.addListener) motion.addListener(updatePlayback);
  select(0);
})();
