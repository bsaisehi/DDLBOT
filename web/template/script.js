"use strict";

/*
 * ============================================================
 * VoidXDevs Web Player
 * ============================================================
 */

const siteConfig = window.siteConfig || {};

const videoUrl = siteConfig.videoUrl || "";
const watermarkText = siteConfig.watermarkText || "VoidXDevs";

let voidPlayer = null;

/* ============================================================
   DOM READY
============================================================ */

document.addEventListener("DOMContentLoaded", () => {
  initPlayer();
  initMenu();
  initModals();
  initKeyboard();
  initPage();
});

/* ============================================================
   PLYR
============================================================ */

function initPlayer() {
  const video = document.getElementById("voidVideo");

  if (!video) {
    console.warn("VoidXDevs: video element not found.");
    return;
  }

  if (typeof Plyr === "undefined") {
    console.warn(
      "VoidXDevs: Plyr library was not loaded."
    );
    return;
  }

  voidPlayer = new Plyr(video, {
    controls: [
      "play-large",
      "play",
      "progress",
      "current-time",
      "duration",
      "mute",
      "volume",
      "settings",
      "pip",
      "fullscreen"
    ],

    settings: [
      "quality",
      "speed"
    ],

    speed: {
      selected: 1,
      options: [
        0.5,
        0.75,
        1,
        1.25,
        1.5,
        1.75,
        2
      ]
    },

    seekTime: 10,

    keyboard: {
      focused: true,
      global: true
    },

    tooltips: {
      controls: true,
      seek: true
    },

    fullscreen: {
      enabled: true,
      fallback: true,
      iosNative: true
    },

    clickToPlay: true,

    hideControls: true,

    disableContextMenu: true
  });

  voidPlayer.on("ready", () => {
    console.log(
      `${watermarkText}: player ready`
    );
  });

  voidPlayer.on("playing", () => {
    document.body.classList.add("video-playing");
  });

  voidPlayer.on("pause", () => {
    document.body.classList.remove("video-playing");
  });

  voidPlayer.on("error", () => {
    showToast(
      "Unable to play this video."
    );
  });
}

/* ============================================================
   SIDE MENU
============================================================ */

function initMenu() {
  const menu = document.getElementById("voidMenu");
  const openButton = document.getElementById("voidMenuBtn");
  const closeButton = document.getElementById("voidMenuClose");

  if (openButton) {
    openButton.addEventListener(
      "click",
      () => openMenu()
    );
  }

  if (closeButton) {
    closeButton.addEventListener(
      "click",
      () => closeMenu()
    );
  }

  document.addEventListener("click", (event) => {
    if (!menu) return;

    if (!menu.classList.contains("active")) {
      return;
    }

    const insideMenu =
      menu.contains(event.target);

    const menuButton =
      openButton &&
      openButton.contains(event.target);

    if (!insideMenu && !menuButton) {
      closeMenu();
    }
  });
}

function openMenu() {
  const menu = document.getElementById("voidMenu");

  if (!menu) return;

  menu.classList.add("active");
  document.body.classList.add("menu-open");
}

function closeMenu() {
  const menu = document.getElementById("voidMenu");

  if (!menu) return;

  menu.classList.remove("active");
  document.body.classList.remove("menu-open");
}

/* ============================================================
   SUPPORT MODAL
============================================================ */

function toggleSupport() {
  const modal =
    document.getElementById("voidSupport");

  if (!modal) return;

  const isOpen =
    modal.classList.contains("active");

  if (isOpen) {
    closeSupport();
  } else {
    openSupport();
  }
}

function openSupport() {
  const modal =
    document.getElementById("voidSupport");

  if (!modal) return;

  modal.classList.add("active");
  document.body.classList.add("modal-open");
}

function closeSupport() {
  const modal =
    document.getElementById("voidSupport");

  if (!modal) return;

  modal.classList.remove("active");
  document.body.classList.remove("modal-open");
}

/* ============================================================
   SECURITY MODAL
============================================================ */

function openSecurity() {
  const modal =
    document.getElementById("voidSecurity");

  if (!modal) return;

  modal.classList.add("active");
  document.body.classList.add("modal-open");
}

function closeSecurity() {
  const modal =
    document.getElementById("voidSecurity");

  if (!modal) return;

  modal.classList.remove("active");
  document.body.classList.remove("modal-open");
}

/* ============================================================
   MODAL CLICK HANDLING
============================================================ */

function initModals() {
  const support =
    document.getElementById("voidSupport");

  const security =
    document.getElementById("voidSecurity");

  if (support) {
    support.addEventListener(
      "click",
      (event) => {
        if (event.target === support) {
          closeSupport();
        }
      }
    );
  }

  if (security) {
    security.addEventListener(
      "click",
      (event) => {
        if (event.target === security) {
          closeSecurity();
        }
      }
    );
  }
}

/* ============================================================
   OPEN EXTERNAL VIDEO PLAYER
============================================================ */

function playIntent(packageName) {

  if (!videoUrl) {
    showToast(
      "Video URL is unavailable."
    );
    return;
  }

  if (!packageName) {
    window.open(
      videoUrl,
      "_blank",
      "noopener,noreferrer"
    );

    return;
  }

  /*
   * Android Intent URL.
   *
   * This is intended for Android browsers.
   */

  const urlWithoutProtocol =
    videoUrl.replace(
      /^https?:\/\//i,
      ""
    );

  const intent =
    "intent://" +
    urlWithoutProtocol +
    "#Intent;" +
    "scheme=https;" +
    "package=" +
    encodeURIComponent(packageName) +
    ";end";

  let fallbackTimer;

  const cancelFallback = () => {
    clearTimeout(fallbackTimer);
  };

  window.addEventListener(
    "blur",
    cancelFallback,
    { once: true }
  );

  try {
    window.location.href = intent;
  } catch (error) {
    console.warn(
      "Android intent failed:",
      error
    );

    window.open(
      videoUrl,
      "_blank",
      "noopener,noreferrer"
    );

    return;
  }

  /*
   * If app isn't installed, return to browser
   * after a short delay.
   */

  fallbackTimer = setTimeout(() => {

    if (!document.hidden) {

      window.open(
        videoUrl,
        "_blank",
        "noopener,noreferrer"
      );

    }

  }, 1500);
}

/* ============================================================
   SHARE
============================================================ */

async function shareLink() {

  const currentUrl =
    window.location.href;

  const shareData = {
    title:
      document.title ||
      "VoidXDevs",

    text:
      "Watch this file on VoidXDevs",

    url: currentUrl
  };

  /*
   * Native Android/iOS/Web Share
   */

  if (
    navigator.share &&
    typeof navigator.share === "function"
  ) {

    try {

      await navigator.share(
        shareData
      );

      showToast(
        "Link shared successfully."
      );

      return;

    } catch (error) {

      if (
        error &&
        error.name === "AbortError"
      ) {
        return;
      }
    }
  }

  /*
   * Clipboard
   */

  try {

    if (
      navigator.clipboard &&
      window.isSecureContext
    ) {

      await navigator.clipboard.writeText(
        currentUrl
      );

      showToast(
        "Link copied to clipboard."
      );

      return;
    }

  } catch (error) {
    console.warn(
      "Clipboard API failed:",
      error
    );
  }

  /*
   * Legacy clipboard fallback
   */

  try {

    const textarea =
      document.createElement("textarea");

    textarea.value = currentUrl;

    textarea.style.position = "fixed";
    textarea.style.left = "-9999px";
    textarea.style.top = "0";

    document.body.appendChild(
      textarea
    );

    textarea.focus();
    textarea.select();

    const copied =
      document.execCommand("copy");

    textarea.remove();

    if (copied) {

      showToast(
        "Link copied to clipboard."
      );

    } else {

      showToast(
        "Please copy the page URL manually."
      );
    }

  } catch (error) {

    showToast(
      "Unable to copy the link."
    );
  }
}

/* ============================================================
   TOAST
============================================================ */

let toastTimer = null;

function showToast(message) {

  let toast =
    document.getElementById(
      "voidToast"
    );

  if (!toast) {

    toast =
      document.createElement("div");

    toast.id = "voidToast";

    toast.innerHTML = `
      <i class="fa-solid fa-circle-check"></i>
      <span></span>
    `;

    Object.assign(
      toast.style,
      {
        position: "fixed",
        left: "50%",
        bottom: "25px",
        zIndex: "10000",

        display: "flex",
        alignItems: "center",
        gap: "9px",

        padding: "11px 15px",

        color: "#fff",

        background:
          "rgba(13,16,24,.96)",

        border:
          "1px solid rgba(139,92,246,.30)",

        borderRadius: "11px",

        boxShadow:
          "0 15px 45px rgba(0,0,0,.45)",

        fontFamily:
          "Inter, sans-serif",

        fontSize: "11px",
        fontWeight: "600",

        opacity: "0",

        pointerEvents: "none",

        transform:
          "translate(-50%, 20px)",

        transition:
          "opacity .25s ease, transform .25s ease",

        backdropFilter:
          "blur(15px)"
      }
    );

    const icon =
      toast.querySelector("i");

    if (icon) {
      icon.style.color =
        "#a78bfa";
    }

    document.body.appendChild(
      toast
    );
  }

  const text =
    toast.querySelector("span");

  if (text) {
    text.textContent = message;
  }

  clearTimeout(toastTimer);

  requestAnimationFrame(() => {

    toast.style.opacity = "1";

    toast.style.transform =
      "translate(-50%, 0)";
  });

  toastTimer =
    setTimeout(() => {

      toast.style.opacity = "0";

      toast.style.transform =
        "translate(-50%, 20px)";

    }, 2500);
}

/* ============================================================
   KEYBOARD CONTROLS
============================================================ */

function initKeyboard() {

  document.addEventListener(
    "keydown",
    (event) => {

      /*
       * ESC
       */

      if (event.key === "Escape") {

        closeMenu();
        closeSupport();
        closeSecurity();

        return;
      }

      /*
       * Don't hijack keyboard controls
       * inside form fields.
       */

      const tag =
        document.activeElement?.tagName;

      if (
        tag === "INPUT" ||
        tag === "TEXTAREA" ||
        tag === "SELECT"
      ) {
        return;
      }

      /*
       * SPACE = play/pause
       */

      if (
        event.code === "Space" &&
        !event.ctrlKey &&
        !event.metaKey &&
        !event.altKey
      ) {

        event.preventDefault();

        if (voidPlayer) {
          voidPlayer.togglePlay();
        }

        return;
      }

      /*
       * M = mute
       */

      if (
        event.key.toLowerCase() === "m"
      ) {

        if (voidPlayer) {
          voidPlayer.muted =
            !voidPlayer.muted;
        }

        return;
      }

      /*
       * F = fullscreen
       */

      if (
        event.key.toLowerCase() === "f"
      ) {

        if (voidPlayer) {
          voidPlayer.fullscreen.toggle();
        }

        return;
      }

      /*
       * LEFT = -10 seconds
       */

      if (
        event.key === "ArrowLeft"
      ) {

        if (voidPlayer) {
          voidPlayer.currentTime =
            Math.max(
              0,
              voidPlayer.currentTime - 10
            );
        }

        return;
      }

      /*
       * RIGHT = +10 seconds
       */

      if (
        event.key === "ArrowRight"
      ) {

        if (voidPlayer) {
          voidPlayer.currentTime =
            Math.min(
              voidPlayer.duration || Infinity,
              voidPlayer.currentTime + 10
            );
        }

        return;
      }
    }
  );
}

/* ============================================================
   PAGE
============================================================ */

function initPage() {

  const video =
    document.getElementById(
      "voidVideo"
    );

  if (!video) return;

  video.addEventListener(
    "loadedmetadata",
    () => {

      console.log(
        `${watermarkText}: video metadata loaded`
      );

    }
  );

  video.addEventListener(
    "error",
    () => {

      showToast(
        "Video could not be loaded."
      );

    }
  );

  /*
   * Stop background animation when tab
   * is hidden to save mobile resources.
   */

  document.addEventListener(
    "visibilitychange",
    () => {

      document
        .querySelectorAll(".void-orb")
        .forEach((orb) => {

          orb.style.animationPlayState =
            document.hidden
              ? "paused"
              : "running";

        });
    }
  );

  /*
   * Prevent accidental image dragging.
   */

  document
    .querySelectorAll("img")
    .forEach((image) => {

      image.addEventListener(
        "dragstart",
        (event) => {
          event.preventDefault();
        }
      );

    });
}

/* ============================================================
   OPTIONAL RIGHT CLICK PROTECTION
============================================================ */

/*
 * This is NOT DRM.
 *
 * It only prevents casual right-clicking.
 * Anyone with browser/network access can still inspect
 * resources. Real content protection must be server-side.
 */

document.addEventListener(
  "contextmenu",
  (event) => {

    const target =
      event.target;

    const tag =
      target?.tagName;

    /*
     * Keep browser context menus usable
     * for editable elements.
     */

    if (
      tag === "INPUT" ||
      tag === "TEXTAREA" ||
      tag === "SELECT"
    ) {
      return;
    }

    event.preventDefault();
  }
);

/* ============================================================
   EXPORT FOR INLINE HTML
============================================================ */

window.playIntent = playIntent;
window.shareLink = shareLink;
window.toggleSupport = toggleSupport;
window.closeSecurity = closeSecurity;
window.openSecurity = openSecurity;

/* ============================================================
   STARTUP
============================================================ */

console.log(
  "%c VoidXDevs ",
  "background:#8b5cf6;color:#fff;font-weight:700;padding:4px 9px;border-radius:5px"
);

console.log(
  "VoidXDevs player initialized."
);
