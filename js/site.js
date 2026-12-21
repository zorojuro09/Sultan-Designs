/* =====================================================================
   Sultan Aleje — interactions and motion
   Needs: gsap, ScrollTrigger, SplitText, CustomEase (js/vendor), and
   Lenis for smooth scrolling on desktop. Everything degrades to a
   readable static page if a library is missing or motion is reduced.
   ===================================================================== */

(() => {
  const root = document.documentElement;
  const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  const finePointer = window.matchMedia("(hover: hover) and (pointer: fine)").matches;
  const hasGsap = typeof window.gsap !== "undefined";
  const animate = hasGsap && !reduceMotion;
  const isDesktop = () => window.innerWidth > 1024;

  let lenis = null;
  let menuOpen = false;
  let menuBusy = false;

  if (hasGsap) {
    const plugins = [window.ScrollTrigger, window.SplitText, window.CustomEase].filter(Boolean);
    gsap.registerPlugin(...plugins);
    if (window.CustomEase) {
      CustomEase.create("snap", "M0,0 C0.819,0.077 0,1 1,1");
      CustomEase.create("appear", "M0,0 C0.42,0 0.596,1.001 1,1");
      CustomEase.create("pop", "M0,0 C0.175,0.885,0.327,1.41,1,1");
      CustomEase.create("overlay", ".77,0,.181,1.001");
    }
  }
  const ease = (name, fallback) => (window.CustomEase ? name : fallback);

  /* -------------------------------------------------------------------
     Smooth scrolling
     ------------------------------------------------------------------- */
  function initLenis() {
    if (!animate || !isDesktop() || typeof window.Lenis === "undefined") return;
    lenis = new Lenis({ lerp: 0.075, wheelMultiplier: 1, touchMultiplier: 2 });
    if (window.ScrollTrigger) lenis.on("scroll", ScrollTrigger.update);
    gsap.ticker.add((time) => lenis.raf(time * 1000));
    gsap.ticker.lagSmoothing(0);

    document.querySelectorAll('a[href^="#"]').forEach((link) => {
      link.addEventListener("click", (event) => {
        const id = link.getAttribute("href");
        if (id.length < 2) return;
        const target = document.querySelector(id);
        if (!target) return;
        event.preventDefault();
        lenis.scrollTo(target, { offset: -80, duration: 1.6 });
      });
    });
  }

  /* -------------------------------------------------------------------
     Roll links: duplicate the label so it can slide on hover
     ------------------------------------------------------------------- */
  function initRolls() {
    document.querySelectorAll("[data-roll]").forEach((el) => {
      if (el.querySelector(".roll")) return;
      const text = el.textContent.trim();
      el.textContent = "";
      const roll = document.createElement("span");
      roll.className = "roll";
      roll.innerHTML = `<span class="roll__a"></span><span class="roll__b" aria-hidden="true"></span>`;
      roll.firstChild.textContent = text;
      roll.lastChild.textContent = el.dataset.roll || text;
      el.appendChild(roll);
    });
  }

  function setRollText(el, text) {
    const a = el.querySelector(".roll__a");
    const b = el.querySelector(".roll__b");
    if (a) a.textContent = text;
    if (b) b.textContent = text;
  }

  /* -------------------------------------------------------------------
     Custom cursor (follows with a little lag, shows labels)
     ------------------------------------------------------------------- */
  function initCursor() {
    if (!finePointer) return;
    const cursor = document.createElement("div");
    cursor.className = "cursor";
    cursor.setAttribute("aria-hidden", "true");
    cursor.innerHTML = '<span class="cursor__label"></span>';
    document.body.appendChild(cursor);
    const label = cursor.firstChild;

    const offset = 22;
    let mx = -100, my = -100, cx = -100, cy = -100;
    let first = true;

    window.addEventListener("mousemove", (e) => {
      mx = e.clientX + offset;
      my = e.clientY + offset;
      if (first) { cx = mx; cy = my; first = false; }
      cursor.classList.add("is-visible");
    }, { passive: true });
    document.addEventListener("mouseleave", () => cursor.classList.remove("is-visible"));

    const speed = reduceMotion ? 1 : 0.3;
    const loop = () => {
      cx += (mx - cx) * speed;
      cy += (my - cy) * speed;
      const angle = cursor.classList.contains("has-label") ? -7 : 0;
      cursor.style.transform = `translate3d(${cx}px, ${cy}px, 0) rotate(${angle}deg)`;
      requestAnimationFrame(loop);
    };
    loop();

    document.addEventListener("mouseover", (e) => {
      const target = e.target.closest("[data-cursor]");
      if (target) {
        label.textContent = target.dataset.cursor;
        cursor.classList.add("has-label");
      }
    });
    document.addEventListener("mouseout", (e) => {
      const target = e.target.closest("[data-cursor]");
      if (target && !target.contains(e.relatedTarget)) cursor.classList.remove("has-label");
    });
  }

  /* -------------------------------------------------------------------
     Video preview that follows the pointer over [data-preview] words.
     Each hover plays a random clip from the nearest [data-preview-pool]
     (selected work + UI playground), never the same one twice in a row.
     ------------------------------------------------------------------- */
  function initPreview() {
    const triggers = document.querySelectorAll("[data-preview]");
    if (!finePointer || !triggers.length) return;
    const box = document.createElement("div");
    box.className = "preview";
    box.setAttribute("aria-hidden", "true");
    const video = document.createElement("video");
    video.muted = true;
    video.loop = true;
    video.playsInline = true;
    video.preload = "auto";
    box.appendChild(video);
    document.body.appendChild(box);

    let x = 0, y = 0, tx = 0, ty = 0, raf = null, last = null;
    const follow = () => {
      x += (tx - x) * 0.18;
      y += (ty - y) * 0.18;
      box.style.left = `${x}px`;
      box.style.top = `${y}px`;
      raf = requestAnimationFrame(follow);
    };
    const pick = (el) => {
      const host = el.closest("[data-preview-pool]");
      const pool = (el.dataset.preview || (host && host.dataset.previewPool) || "")
        .split(",").map((s) => s.trim()).filter(Boolean);
      if (!pool.length) return null;
      const options = pool.length > 1 ? pool.filter((s) => s !== last) : pool;
      return (last = options[Math.floor(Math.random() * options.length)]);
    };

    triggers.forEach((el) => {
      el.addEventListener("mouseenter", (e) => {
        const src = pick(el);
        if (!src) return;
        video.poster = src.replace(/\.mp4$/, ".jpg");
        video.src = src;
        video.play().catch(() => {});
        tx = x = e.clientX + 24;
        ty = y = e.clientY - box.offsetHeight / 2;
        box.classList.add("is-visible");
        if (!raf) follow();
      });
      el.addEventListener("mousemove", (e) => {
        tx = e.clientX + 24;
        ty = e.clientY - box.offsetHeight / 2;
      });
      el.addEventListener("mouseleave", () => {
        box.classList.remove("is-visible");
        video.pause();
        cancelAnimationFrame(raf);
        raf = null;
      });
    });
  }

  /* -------------------------------------------------------------------
     Fullscreen menu
     ------------------------------------------------------------------- */
  function initMenu() {
    const toggle = document.querySelector("[data-menu-toggle]");
    const menu = document.querySelector(".menu");
    const inner = menu && menu.querySelector(".menu__inner");
    const page = document.querySelector(".page");
    if (!toggle || !menu || !inner || !page) return;

    const links = () => menu.querySelectorAll(".menu__link > span, .menu__socials a > span");
    let lastFocus = null;
    let pendingClose = false;

    const setLabel = (open) => setRollText(toggle, open ? "Close" : "Menu");

    const open = () => {
      if (menuBusy || menuOpen) return;
      menuOpen = true;
      lastFocus = document.activeElement;
      menu.classList.add("is-open");
      menu.removeAttribute("inert");
      toggle.setAttribute("aria-expanded", "true");
      document.body.style.overflow = "hidden";
      if (lenis) lenis.stop();

      if (!animate) {
        menu.style.clipPath = "none";
        setLabel(true);
        menu.querySelector("a")?.focus();
        return;
      }

      menuBusy = true;
      gsap.set(menu, { clipPath: "polygon(0% 0%, 100% 0%, 100% 0%, 0% 0%)" });
      gsap.set(inner, { rotation: -15, x: -100, y: -100, scale: 1.5, opacity: 0.25 });
      gsap.set(page, { transformOrigin: `50% ${window.scrollY + window.innerHeight / 2}px` });

      const tl = gsap.timeline({
        defaults: { ease: "power4.inOut", duration: 1.6 },
        onComplete: () => {
          menuBusy = false;
          if (pendingClose) { pendingClose = false; close(); return; }
          menu.querySelector("a")?.focus({ preventScroll: true });
        },
      });
      tl.to(page, { rotation: 10, x: 300, y: 450, scale: 1.5, opacity: 0 }, 0);
      tl.to(inner, { rotation: 0, x: 0, y: 0, scale: 1, opacity: 1 }, 0);
      tl.to(menu, { clipPath: "polygon(0% 0%, 100% 0%, 100% 175%, 0% 100%)" }, 0);
      tl.fromTo(links(), { yPercent: 110 }, { yPercent: 0, duration: 1.2, ease: "power4.out", stagger: 0.05 }, 0.65);
      gsap.delayedCall(0.9, () => setLabel(true));
    };

    const close = (instant = false) => {
      if (!menuOpen) return;
      if (menuBusy) { pendingClose = true; return; }
      const finish = () => {
        menuOpen = false;
        menuBusy = false;
        menu.classList.remove("is-open");
        menu.setAttribute("inert", "");
        toggle.setAttribute("aria-expanded", "false");
        document.body.style.overflow = "";
        if (lenis) lenis.start();
        if (hasGsap) {
          gsap.set([inner, page], { clearProps: "transform,opacity" });
          gsap.set(menu, { clearProps: "clipPath" });
          gsap.set(links(), { clearProps: "transform" });
        } else {
          menu.style.clipPath = "";
        }
        if (lastFocus && lastFocus.focus) lastFocus.focus({ preventScroll: true });
      };

      if (!animate || instant) { setLabel(false); finish(); return; }

      menuBusy = true;
      const tl = gsap.timeline({ defaults: { ease: "power4.inOut", duration: 1.4 }, onComplete: finish });
      tl.to(page, { rotation: 0, x: 0, y: 0, scale: 1, opacity: 1 }, 0);
      tl.to(inner, { rotation: -15, x: -100, y: -100, scale: 1.5, opacity: 0.25 }, 0);
      tl.to(menu, { clipPath: "polygon(0% 0%, 100% 0%, 100% 0%, 0% 0%)" }, 0);
      gsap.delayedCall(0.7, () => setLabel(false));
    };

    menu.setAttribute("inert", "");
    toggle.addEventListener("click", () => (menuOpen ? close() : open()));
    document.addEventListener("keydown", (e) => {
      if (e.key === "Escape" && menuOpen) close();
      if (e.key === "Tab" && menuOpen) {
        const focusables = [toggle, ...menu.querySelectorAll("a, button")];
        const first = focusables[0];
        const last = focusables[focusables.length - 1];
        if (e.shiftKey && document.activeElement === first) { e.preventDefault(); last.focus(); }
        else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); }
      }
    });
    menu.querySelectorAll('a[href^="#"]').forEach((a) => a.addEventListener("click", () => close(true)));

    window.__closeMenuInstant = () => close(true);
  }

  /* -------------------------------------------------------------------
     Page transitions between internal pages
     ------------------------------------------------------------------- */
  function initPageTransition() {
    const wrap = document.querySelector(".transition");
    const overlay = wrap && wrap.querySelector(".transition__overlay");
    const page = document.querySelector(".page");
    const menuInner = document.querySelector(".menu__inner");
    if (!wrap || !overlay || !page || !animate) return;

    const reset = () => {
      wrap.style.display = "none";
      gsap.set(overlay, { clipPath: "polygon(0% 0%, 100% 0%, 100% 0%, 0% 0%)", clearProps: "backgroundColor" });
      gsap.set([page, menuInner].filter(Boolean), { clearProps: "transform,opacity" });
    };
    window.addEventListener("pageshow", (e) => { if (e.persisted) reset(); });

    const play = (url) => {
      wrap.style.display = "block";
      const styles = getComputedStyle(root);
      const from = styles.getPropertyValue("--surface").trim();
      const to = styles.getPropertyValue("--bg").trim();
      const targets = [page];
      if (menuOpen && menuInner) targets.push(menuInner);
      gsap.set(page, { transformOrigin: `50% ${window.scrollY + window.innerHeight / 2}px` });

      const tl = gsap.timeline({
        defaults: { ease: "power4.inOut", duration: 1.5 },
        onComplete: () => { window.location.href = url; },
      });
      tl.to(targets, { rotation: 10, x: 300, y: -450, scale: 1.5, opacity: 0 }, 0);
      tl.to(overlay, { clipPath: "polygon(0% 0%, 100% 0%, 100% 175%, 0% 100%)" }, 0);
      tl.fromTo(overlay, { backgroundColor: from }, { backgroundColor: to, duration: 0.9 }, 0.6);
    };

    document.addEventListener("click", (e) => {
      const link = e.target.closest("a[href]");
      if (!link || e.defaultPrevented) return;
      if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
      if (link.target && link.target !== "_self") return;
      if (link.hasAttribute("download") || link.dataset.noTransition !== undefined) return;
      const url = new URL(link.href, window.location.href);
      if (url.origin !== window.location.origin) return;
      if (url.pathname === window.location.pathname && url.search === window.location.search) return;
      e.preventDefault();
      play(url.href);
    });
  }

  /* -------------------------------------------------------------------
     Text and element reveals
     ------------------------------------------------------------------- */
  function prepared(el) { el.classList.add("is-prepared"); }

  function initSplitHeadings() {
    document.querySelectorAll("[data-split]").forEach((el) => {
      if (!animate || !window.SplitText) return prepared(el);
      const split = new SplitText(el, { type: "words,chars", wordsClass: "split-word", charsClass: "split-char" });
      gsap.set(split.chars, { yPercent: 130 });
      prepared(el);
      const immediate = el.hasAttribute("data-immediate");
      gsap.to(split.chars, {
        yPercent: 0,
        stagger: 0.022,
        duration: 1.4,
        ease: "power4.out",
        delay: immediate ? 0.25 : 0,
        scrollTrigger: immediate ? undefined : { trigger: el, start: "top 92%", once: true },
      });
    });
  }

  function initLines() {
    document.querySelectorAll("[data-lines]").forEach((el) => {
      if (!animate || !window.SplitText) return prepared(el);
      const split = new SplitText(el, { type: "lines", linesClass: "split-line", mask: "lines" });
      gsap.set(split.lines, { yPercent: 110 });
      prepared(el);
      gsap.to(split.lines, {
        yPercent: 0,
        duration: 1.2,
        ease: "power4.out",
        stagger: 0.1,
        scrollTrigger: { trigger: el, start: "top 92%", once: true },
      });
    });
  }

  function initWords() {
    document.querySelectorAll("[data-words]").forEach((el) => {
      if (!animate || !window.SplitText) return prepared(el);
      const split = new SplitText(el, { type: "words", wordsClass: "split-word-inner", mask: "words" });
      gsap.set(split.words, { yPercent: 100 });
      prepared(el);
      gsap.to(split.words, {
        yPercent: 0,
        duration: 0.6,
        ease: "power2.out",
        stagger: 0.02,
        scrollTrigger: { trigger: el, start: "top 95%", once: true },
      });
    });
  }

  function initMono() {
    if (!animate || !window.ScrollTrigger) return;
    document.querySelectorAll("[data-mono]").forEach((el) => {
      const inner = document.createElement("span");
      while (el.firstChild) inner.appendChild(el.firstChild);
      const mask = document.createElement("span");
      mask.className = "mono-mask";
      mask.appendChild(inner);
      el.appendChild(mask);
      gsap.fromTo(inner, { yPercent: 120, scale: 0.9 }, {
        yPercent: 0, scale: 1, duration: 1, ease: ease("snap", "power3.out"),
        scrollTrigger: { trigger: el, start: "top 95%", once: true },
      });
    });
  }

  function initVisuals() {
    if (!animate || !window.ScrollTrigger) return;
    document.querySelectorAll(".visual__curtain").forEach((curtain) => {
      gsap.to(curtain, {
        height: "0%",
        duration: 0.7,
        ease: ease("appear", "power2.inOut"),
        scrollTrigger: { trigger: curtain.parentElement, start: "top bottom-=10%", once: true },
      });
    });

    const groups = new Map();
    document.querySelectorAll(".grow-in").forEach((el) => {
      const key = el.parentElement;
      if (!groups.has(key)) groups.set(key, []);
      groups.get(key).push(el);
    });
    groups.forEach((items) => {
      gsap.set(items, { opacity: 0, scale: 0.6 });
      items.forEach((el, i) => {
        gsap.to(el, {
          opacity: 1, scale: 1, duration: 1, delay: i * 0.06, ease: ease("pop", "back.out(1.6)"),
          scrollTrigger: { trigger: el, start: "top 95%", once: true },
        });
      });
    });

    document.querySelectorAll("[data-fade]").forEach((el) => {
      gsap.fromTo(el, { opacity: 0, y: 40 }, {
        opacity: 1, y: 0, duration: 1.4, ease: "power4.out",
        delay: parseFloat(el.dataset.fade) || 0,
        scrollTrigger: { trigger: el, start: "top 95%", once: true },
      });
    });

    document.querySelectorAll(".cta__inline-visual").forEach((el) => {
      const width = () => (window.innerWidth <= 767 ? "1.1em" : "1.4em");
      gsap.fromTo(el, { width: 0 }, {
        width: width(), duration: 1.2, delay: 0.3, ease: ease("snap", "power3.inOut"),
        scrollTrigger: { trigger: el, start: "top 95%", once: true },
      });
    });
  }

  /* Hide the hero's floating visual once the work section is on screen */
  function initHeroVisual() {
    const visual = document.querySelector(".hero__visual");
    const sections = document.querySelectorAll("[data-hides-hero-visual]");
    if (!visual || !sections.length) return;
    const showAt = () => window.scrollY < window.innerHeight * 0.5;
    const update = () => visual.classList.toggle("is-hidden", !showAt());
    update();
    window.addEventListener("scroll", update, { passive: true });
  }

  /* -------------------------------------------------------------------
     Footer: "Sultan" writes itself as it scrolls in, and unwrites on the
     way out. Each letter's outline is drawn into a mask with a thick pen,
     one letter after another, tied to the scroll position.
     ------------------------------------------------------------------- */
  function initFooterLogo() {
    const sign = document.querySelector(".footer__sign");
    if (!sign || !animate || !window.ScrollTrigger) return;
    const strokes = [...sign.querySelectorAll(".footer__sign-pen path")];
    if (!strokes.length) return;

    const lengths = strokes.map((p) => p.getTotalLength());
    strokes.forEach((p, i) => {
      p.style.strokeDasharray = `${lengths[i]} ${lengths[i]}`;
      p.style.strokeDashoffset = lengths[i];
    });

    // Longer letters take proportionally longer to write.
    const total = lengths.reduce((a, b) => a + b, 0);
    const tl = gsap.timeline({
      scrollTrigger: { trigger: sign, start: "top 95%", end: "bottom bottom", scrub: 0.6 },
    });
    let at = 0;
    strokes.forEach((p, i) => {
      const d = lengths[i] / total;
      tl.to(p, { strokeDashoffset: 0, ease: "none", duration: d }, at);
      at += d * 0.92;
    });
  }

  /* -------------------------------------------------------------------
     Drag to scroll for the horizontal strip
     ------------------------------------------------------------------- */
  function initStrips() {
    document.querySelectorAll(".strip").forEach((strip) => {
      let down = false, startX = 0, startLeft = 0, moved = 0, velocity = 0, lastX = 0, raf = null;
      strip.addEventListener("pointerdown", (e) => {
        if (e.pointerType !== "mouse") return;
        down = true; moved = 0;
        startX = lastX = e.clientX;
        startLeft = strip.scrollLeft;
        cancelAnimationFrame(raf);
      });
      window.addEventListener("pointermove", (e) => {
        if (!down) return;
        const dx = e.clientX - startX;
        moved = Math.max(moved, Math.abs(dx));
        if (moved > 4) strip.classList.add("is-dragging");
        velocity = e.clientX - lastX;
        lastX = e.clientX;
        strip.scrollLeft = startLeft - dx;
      });
      window.addEventListener("pointerup", () => {
        if (!down) return;
        down = false;
        const glide = () => {
          velocity *= 0.94;
          strip.scrollLeft -= velocity;
          if (Math.abs(velocity) > 0.4 && !reduceMotion) raf = requestAnimationFrame(glide);
          else strip.classList.remove("is-dragging");
        };
        glide();
      });
      strip.addEventListener("click", (e) => { if (moved > 4) e.preventDefault(); }, true);
    });
  }

  /* -------------------------------------------------------------------
     Work filters
     ------------------------------------------------------------------- */
  function initFilters() {
    const buttons = document.querySelectorAll("[data-filter]");
    const cards = document.querySelectorAll("[data-tags]");
    const empty = document.querySelector("[data-empty]");
    if (!buttons.length || !cards.length) return;

    const apply = (value, fromClick) => {
      buttons.forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.filter === value)));
      const show = [...cards].filter((c) => value === "all" || c.dataset.tags.split(" ").includes(value));
      const run = () => {
        cards.forEach((c) => { c.hidden = !show.includes(c); });
        if (empty) empty.hidden = show.length > 0;
        if (window.ScrollTrigger) ScrollTrigger.refresh();
        if (animate && fromClick) {
          gsap.fromTo(show, { opacity: 0, y: 30 }, { opacity: 1, y: 0, duration: 0.9, ease: "power4.out", stagger: 0.06 });
          show.forEach((c) => c.querySelectorAll(".visual__curtain").forEach((cur) => gsap.set(cur, { height: "0%" })));
        }
      };
      if (animate && fromClick) {
        gsap.to([...cards].filter((c) => !c.hidden), { opacity: 0, y: -20, duration: 0.3, ease: "power2.in", onComplete: run });
      } else run();
      if (fromClick) {
        const url = new URL(window.location.href);
        if (value === "all") url.searchParams.delete("filter");
        else url.searchParams.set("filter", value);
        history.replaceState(null, "", url);
      }
    };

    buttons.forEach((b) => b.addEventListener("click", () => apply(b.dataset.filter, true)));
    const initial = new URLSearchParams(window.location.search).get("filter");
    if (initial && [...buttons].some((b) => b.dataset.filter === initial)) apply(initial, false);
  }

  /* -------------------------------------------------------------------
     Boot
     ------------------------------------------------------------------- */
  /* -------------------------------------------------------------------
     Playground videos: play only while on screen, never with reduced motion
     ------------------------------------------------------------------- */
  function initVideos() {
    const videos = document.querySelectorAll("video[data-autoplay]");
    if (!videos.length || reduceMotion || !("IntersectionObserver" in window)) return;
    const io = new IntersectionObserver((entries) => {
      entries.forEach(({ target, isIntersecting }) => {
        if (isIntersecting) {
          const p = target.play();
          if (p && p.catch) p.catch(() => {});
        } else {
          target.pause();
        }
      });
    }, { rootMargin: "200px 0px" });
    videos.forEach((v) => io.observe(v));
  }

  const start = () => {
    initRolls();
    initLenis();
    initCursor();
    initPreview();
    initMenu();
    initPageTransition();
    initFilters();
    initStrips();
    initVideos();
    initHeroVisual();
    initSplitHeadings();
    initLines();
    initWords();
    initMono();
    initVisuals();
    initFooterLogo();
    requestAnimationFrame(() => root.classList.add("is-loaded"));
    if (window.ScrollTrigger) window.addEventListener("load", () => ScrollTrigger.refresh());
  };

  const fontsReady = document.fonts && document.fonts.ready ? document.fonts.ready : Promise.resolve();
  Promise.race([fontsReady, new Promise((r) => setTimeout(r, 1500))]).then(start);
})();
