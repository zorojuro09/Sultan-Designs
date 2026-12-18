const prefersReducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)");
const desktopQuery = window.matchMedia("(min-width: 1024px)");
const mobileNavQuery = window.matchMedia("(max-width: 48rem)");

function watchMedia(query, handler) {
  if (typeof query.addEventListener === "function") {
    query.addEventListener("change", handler);
    return;
  }

  if (typeof query.addListener === "function") {
    query.addListener(handler);
  }
}

function markReady() {
  requestAnimationFrame(() => {
    requestAnimationFrame(() => {
      document.body.classList.add("is-ready");
    });
  });
}

function initRevealObserver() {
  const revealNodes = document.querySelectorAll("[data-reveal]");

  if (!revealNodes.length) {
    return;
  }

  if (prefersReducedMotion.matches || !("IntersectionObserver" in window)) {
    revealNodes.forEach((node) => node.classList.add("is-visible"));
    return;
  }

  const observer = new IntersectionObserver(
    (entries) => {
      entries.forEach((entry) => {
        if (entry.isIntersecting) {
          entry.target.classList.add("is-visible");
          observer.unobserve(entry.target);
        }
      });
    },
    { threshold: 0.18, rootMargin: "0px 0px -8% 0px" }
  );

  revealNodes.forEach((node) => observer.observe(node));
}

function buildMarquee(track) {
  const direction = track.dataset.marquee;
  const originals = Array.from(track.children).filter((child) => !child.hasAttribute("data-clone"));
  track.querySelectorAll("[data-clone]").forEach((clone) => clone.remove());
  track.classList.remove("is-animated");
  track.style.removeProperty("--marquee-distance");
  track.style.removeProperty("--marquee-duration");

  const shouldAnimate = direction === "horizontal" ? true : desktopQuery.matches;

  if (!shouldAnimate || prefersReducedMotion.matches || !originals.length) {
    return;
  }

  const distance = Math.ceil(direction === "vertical" ? track.scrollHeight : track.scrollWidth);

  if (!distance) {
    return;
  }

  const cloneItem = (item) => {
    const clone = item.cloneNode(true);
    clone.setAttribute("data-clone", "true");
    clone.setAttribute("aria-hidden", "true");
    clone.querySelectorAll("a, button, input, textarea, select").forEach((focusable) => {
      focusable.setAttribute("tabindex", "-1");
    });
    return clone;
  };

  let cloneSetCount = 1;

  if (direction === "horizontal") {
    const viewportWidth = track.parentElement ? track.parentElement.clientWidth : distance;
    cloneSetCount = Math.max(3, Math.ceil((viewportWidth * 3) / distance));
  }

  for (let copyIndex = 0; copyIndex < cloneSetCount; copyIndex += 1) {
    originals.forEach((item) => {
      track.appendChild(cloneItem(item));
    });
  }

  if (direction === "horizontal" || direction === "vertical") {
    const pixelsPerSecond = direction === "horizontal" ? 90 : 65;
    const durationSeconds = Math.max(distance / pixelsPerSecond, direction === "horizontal" ? 18 : 22);

    track.style.setProperty("--marquee-distance", `${distance}px`);
    track.style.setProperty("--marquee-duration", `${durationSeconds.toFixed(2)}s`);
  }

  track.classList.add("is-animated");
}

function initMarquees() {
  document.querySelectorAll("[data-marquee]").forEach((track) => buildMarquee(track));
}

function initTapFeedback() {
  document.querySelectorAll("a, button").forEach((element) => {
    const release = () => element.classList.remove("is-pressed");

    element.addEventListener("pointerdown", () => {
      element.classList.add("is-pressed");
    });
    element.addEventListener("pointerup", release);
    element.addEventListener("pointerleave", release);
    element.addEventListener("blur", release);
  });
}

function initMobileNavigation() {
  const wrapper = document.querySelector(".mobile-nav-wrapper");
  const shell = document.querySelector(".main-site-container");
  const sidebar = document.querySelector(".sidebar-container");
  const hamburger = document.querySelector(".site-header__hamburger");
  const overlay = document.querySelector(".mobile-nav-overlay");

  if (!wrapper || !shell || !sidebar || !hamburger || !overlay) {
    return;
  }

  const focusableSelector = [
    "a[href]",
    "button:not([disabled])",
    "input:not([disabled])",
    "select:not([disabled])",
    "textarea:not([disabled])",
    "[tabindex]:not([tabindex='-1'])"
  ].join(", ");

  let lockedScrollY = 0;
  let lastFocusedElement = null;

  sidebar.tabIndex = -1;

  const getFocusableElements = () =>
    Array.from(sidebar.querySelectorAll(focusableSelector)).filter(
      (element) => !element.hasAttribute("disabled") && element.getAttribute("aria-hidden") !== "true"
    );

  const isOpen = () => document.body.classList.contains("is-mobile-nav-open");

  const syncMenuState = (open) => {
    document.body.classList.toggle("is-mobile-nav-open", open);
    wrapper.classList.toggle("is-mobile-nav-open", open);
    hamburger.classList.toggle("is-active", open);
    hamburger.setAttribute("aria-expanded", open ? "true" : "false");
    hamburger.setAttribute("aria-label", open ? "Close navigation menu" : "Open navigation menu");
    sidebar.setAttribute("aria-hidden", open ? "false" : "true");
  };

  const lockScroll = () => {
    lockedScrollY = window.scrollY || window.pageYOffset || 0;
    document.body.style.position = "fixed";
    document.body.style.top = `-${lockedScrollY}px`;
    document.body.style.left = "0";
    document.body.style.right = "0";
    document.body.style.width = "100%";
  };

  const unlockScroll = () => {
    document.body.style.position = "";
    document.body.style.top = "";
    document.body.style.left = "";
    document.body.style.right = "";
    document.body.style.width = "";
    window.scrollTo(0, lockedScrollY);
  };

  const openMenu = () => {
    if (!mobileNavQuery.matches || isOpen()) {
      return;
    }

    lastFocusedElement = document.activeElement instanceof HTMLElement ? document.activeElement : hamburger;
    lockScroll();
    syncMenuState(true);

    const [firstFocusable] = getFocusableElements();
    const focusTarget = firstFocusable || sidebar;
    const focusDelay = prefersReducedMotion.matches ? 0 : 180;

    window.setTimeout(() => {
      focusTarget.focus({ preventScroll: true });
    }, focusDelay);
  };

  const closeMenu = ({ restoreFocus = true } = {}) => {
    if (!isOpen()) {
      return;
    }

    syncMenuState(false);
    unlockScroll();

    if (restoreFocus && lastFocusedElement && typeof lastFocusedElement.focus === "function") {
      window.setTimeout(() => {
        lastFocusedElement.focus({ preventScroll: true });
      }, 0);
    }
  };

  const trapFocus = (event) => {
    const focusableElements = getFocusableElements();

    if (!focusableElements.length) {
      event.preventDefault();
      sidebar.focus({ preventScroll: true });
      return;
    }

    const first = focusableElements[0];
    const last = focusableElements[focusableElements.length - 1];

    if (event.shiftKey && document.activeElement === first) {
      event.preventDefault();
      last.focus({ preventScroll: true });
      return;
    }

    if (!event.shiftKey && document.activeElement === last) {
      event.preventDefault();
      first.focus({ preventScroll: true });
    }
  };

  hamburger.addEventListener("click", (event) => {
    if (!mobileNavQuery.matches) {
      return;
    }

    event.stopPropagation();

    if (isOpen()) {
      closeMenu();
      return;
    }

    openMenu();
  });

  overlay.addEventListener("click", () => {
    closeMenu();
  });

  shell.addEventListener(
    "click",
    (event) => {
      if (!isOpen() || !mobileNavQuery.matches) {
        return;
      }

      if (hamburger.contains(event.target)) {
        return;
      }

      event.preventDefault();
      event.stopPropagation();
      closeMenu();
    },
    true
  );

  sidebar.querySelectorAll("a[href]").forEach((link) => {
    link.addEventListener("click", () => {
      closeMenu({ restoreFocus: false });
    });
  });

  document.addEventListener("keydown", (event) => {
    if (!isOpen()) {
      return;
    }

    if (event.key === "Escape") {
      event.preventDefault();
      closeMenu();
      return;
    }

    if (event.key === "Tab") {
      trapFocus(event);
    }
  });

  watchMedia(mobileNavQuery, () => {
    if (!mobileNavQuery.matches) {
      closeMenu({ restoreFocus: false });
    }
  });
}

function initPageTransitions() {
  const links = document.querySelectorAll("a[href]");

  links.forEach((link) => {
    const href = link.getAttribute("href");

    if (!href || href.startsWith("#") || link.hasAttribute("download")) {
      return;
    }

    if (href.startsWith("mailto:") || href.startsWith("tel:") || link.target === "_blank") {
      return;
    }

    let url;

    try {
      url = new URL(link.href, window.location.href);
    } catch {
      return;
    }

    if (url.origin !== window.location.origin) {
      return;
    }

    link.addEventListener("click", (event) => {
      if (event.defaultPrevented || event.button !== 0 || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) {
        return;
      }

      event.preventDefault();
      document.body.classList.add("is-transitioning");
      window.setTimeout(() => {
        window.location.href = url.href;
      }, 220);
    });
  });
}

function initHamburger() {
  initMobileNavigation();
}

function initMusicPlayer() {
  const playButton = document.querySelector(".music-card__play-button");

  if (!playButton) {
    return;
  }

  playButton.addEventListener("click", () => {
    // Add animation class
    playButton.classList.add("is-playing");

    // Remove animation class after it completes
    setTimeout(() => {
      playButton.classList.remove("is-playing");
    }, 600);

    // Redirect to Spotify after a short delay
    setTimeout(() => {
      window.open("https://open.spotify.com/album/5jqvO2VFTZ4n5MlE393wwT?si=YwLcP05wTmKbeqcH-MQVzQ", "_blank");
    }, 300);
  });
}

function initHoverPill(container, selector) {
  const items = container ? Array.from(container.querySelectorAll(selector)) : [];

  if (!container || !items.length) {
    return;
  }

  let pill = container.querySelector(".nav-pill");

  if (!pill) {
    pill = document.createElement("div");
    pill.className = "nav-pill";
    container.appendChild(pill);
  }

  const updatePillPosition = (item) => {
    if (!item || item.classList.contains("is-active")) {
      pill.style.opacity = "0";
      return;
    }

    pill.style.left = item.offsetLeft + "px";
    pill.style.width = item.offsetWidth + "px";
    pill.style.opacity = "1";
  };

  items.forEach((item) => {
    item.addEventListener("mouseenter", () => updatePillPosition(item));
    item.addEventListener("focus", () => updatePillPosition(item));
  });

  container.addEventListener("mouseleave", () => {
    pill.style.opacity = "0";
  });

  container.addEventListener("focusout", () => {
    pill.style.opacity = "0";
  });
}

function initNavPill() {
  initHoverPill(document.querySelector(".site-nav"), ".site-nav__link");
  initHoverPill(document.querySelector(".project-filters"), ".project-filter");
}

function initHeroLetterInteraction() {
  const heading = document.querySelector(".page-home .hero-title");
  if (!heading || heading.dataset.lettersReady) return;
  heading.dataset.lettersReady = "true";
  heading.setAttribute("aria-label", heading.textContent.trim());

  const walker = document.createTreeWalker(heading, NodeFilter.SHOW_TEXT);
  const textNodes = [];
  while (walker.nextNode()) textNodes.push(walker.currentNode);

  textNodes.forEach((node) => {
    const fragment = document.createDocumentFragment();
    node.textContent.split(/(\s+)/).forEach((part) => {
      if (!part) return;
      if (/^\s+$/.test(part)) {
        fragment.appendChild(document.createTextNode(part));
        return;
      }
      const word = document.createElement("span");
      word.className = "hero-word";
      word.setAttribute("aria-hidden", "true");
      Array.from(part).forEach((character) => {
        const letter = document.createElement("span");
        letter.className = "hero-letter";
        letter.textContent = character;
        word.appendChild(letter);
      });
      fragment.appendChild(word);
    });
    node.replaceWith(fragment);
  });

  const animations = new WeakMap();
  const defaultColor = window.getComputedStyle(heading).color;
  const react = (event) => {
    const letter = event.target.closest(".hero-letter");
    if (!letter || !heading.contains(letter)) return;
    const previousHue = Number(letter.dataset.hue || -180);
    const hue = (previousHue + 60 + Math.floor(Math.random() * 240)) % 360;
    letter.dataset.hue = String(hue);
    const previous = animations.get(letter);
    previous?.color.cancel();
    previous?.bounce?.cancel();
    const color = letter.animate(
      [
        { color: `hsl(${hue} 85% 47%)`, offset: 0 },
        { color: `hsl(${hue} 85% 47%)`, offset: 0.8, easing: "ease-out" },
        { color: defaultColor, offset: 1 },
      ],
      { duration: 3000 }
    );
    const state = { color, bounce: null };
    animations.set(letter, state);
    if (prefersReducedMotion.matches) return;

    const direction = Math.random() < 0.5 ? -1 : 1;
    const strength = 0.85 + Math.random() * 0.3;
    const frames = Array.from({ length: 61 }, (_, index) => {
      const time = index / 60;
      const decay = Math.exp(-5 * time);
      const swing = Math.sin(time * Math.PI * 6) * decay * strength;
      const lift = Math.sin(time * Math.PI * 5) * decay * strength;
      if (index === 60) {
        return { transform: "translate(0, 0) rotate(0deg) scale(1)" };
      }
      return {
        transform: `translate(${direction * swing * 0.12}em, ${-lift * 0.22}em) rotate(${direction * swing * 22}deg) scale(${1 + lift * 0.12})`,
      };
    });
    state.bounce = letter.animate(frames, { duration: 1100, easing: "linear" });
  };
  heading.addEventListener("pointerover", react);
  heading.addEventListener("pointerdown", react);
}

function initPageRulers() {
  if (document.querySelector(".page-rulers") || window.matchMedia("(max-width: 48rem)").matches) {
    return;
  }

  const rulers = document.createElement("div");
  rulers.className = "page-rulers";
  rulers.setAttribute("aria-hidden", "true");
  rulers.innerHTML = `
    <div class="page-ruler page-ruler--vertical" data-ruler="vertical"></div>
    <div class="page-guides"></div>
  `;
  document.body.appendChild(rulers);

  const guideLayer = rulers.querySelector(".page-guides");
  const verticalRuler = rulers.querySelector("[data-ruler='vertical']");
  const tickLayer = document.createElement("div");
  tickLayer.className = "page-ruler__ticks";
  verticalRuler.appendChild(tickLayer);
  let lastStart = -1;
  let lastLength = -1;

  const refresh = () => {
    const length = window.innerHeight;
    const offset = Math.max(0, window.scrollY);
    const step = 25;
    const start = Math.floor(offset / step) * step;
    const count = Math.ceil(length / step) + 1;

    tickLayer.style.transform = `translateY(${start - offset}px)`;
    if (start === lastStart && length === lastLength) {
      return;
    }
    lastStart = start;
    lastLength = length;
    const ticks = document.createDocumentFragment();

    for (let index = 0; index <= count; index += 1) {
      const tick = document.createElement("span");
      const value = start + index * step;
      const major = value % 250 === 0;
      tick.className = `page-ruler__tick${major ? " page-ruler__tick--major" : ""}`;
      tick.style.top = `${index * step}px`;

      if (major && value > 0) {
        const label = document.createElement("b");
        label.textContent = String(value);
        tick.appendChild(label);
      }

      ticks.appendChild(tick);
    }
    tickLayer.replaceChildren(ticks);
  };

  const startGuideDrag = (ruler, event) => {
    event.preventDefault();
    const axis = ruler.dataset.ruler;
    const guide = document.createElement("div");
    guide.className = `page-guide page-guide--${axis}`;
    guide.style[axis === "vertical" ? "left" : "top"] = `${axis === "vertical" ? event.clientX : event.clientY}px`;
    guideLayer.appendChild(guide);
    ruler.setPointerCapture(event.pointerId);

    const moveGuide = (moveEvent) => {
      guide.style[axis === "vertical" ? "left" : "top"] = `${axis === "vertical" ? moveEvent.clientX : moveEvent.clientY}px`;
    };

    const finishGuide = () => {
      ruler.removeEventListener("pointermove", moveGuide);
      ruler.removeEventListener("pointerup", finishGuide);
      ruler.removeEventListener("pointercancel", finishGuide);
    };

    ruler.addEventListener("pointermove", moveGuide);
    ruler.addEventListener("pointerup", finishGuide);
    ruler.addEventListener("pointercancel", finishGuide);
  };

  rulers.querySelectorAll("[data-ruler]").forEach((ruler) => {
    ruler.addEventListener("pointerdown", (event) => startGuideDrag(ruler, event));
  });

  guideLayer.addEventListener("dblclick", (event) => {
    const guide = event.target.closest(".page-guide");
    if (guide) {
      guide.remove();
    }
  });

  let framePending = false;
  const scheduleRefresh = () => {
    if (framePending) return;
    framePending = true;
    window.requestAnimationFrame(() => {
      framePending = false;
      refresh();
    });
  };

  refresh();
  window.addEventListener("scroll", scheduleRefresh, { passive: true });
  window.addEventListener("resize", scheduleRefresh);
}

function init() {
  markReady();
  initRevealObserver();
  initMarquees();
  initTapFeedback();
  initPageTransitions();
  initHamburger();
  initMusicPlayer();
  initNavPill();
  initHeroLetterInteraction();
  initPageRulers();
}

init();

window.addEventListener("load", initMarquees);

if (document.fonts && document.fonts.ready && typeof document.fonts.ready.then === "function") {
  document.fonts.ready.then(initMarquees);
}

let resizeTimer;
window.addEventListener("resize", () => {
  window.clearTimeout(resizeTimer);
  resizeTimer = window.setTimeout(() => {
    initMarquees();
  }, 180);
});

watchMedia(desktopQuery, initMarquees);
watchMedia(prefersReducedMotion, initMarquees);
