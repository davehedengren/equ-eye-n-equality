/* Equ-Eye-ne Equality — interactions
   Sticky nav · scroll reveals · stat counters · the ratio-fixer · donate modal */
(function () {
  "use strict";

  var reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  /* ---------- sticky nav shadow ---------- */
  var nav = document.querySelector(".nav");
  function onScroll() {
    if (window.scrollY > 12) nav.classList.add("is-stuck");
    else nav.classList.remove("is-stuck");
  }
  window.addEventListener("scroll", onScroll, { passive: true });
  onScroll();

  /* ---------- scroll reveal (stagger via data-delay → --d) ---------- */
  var reveals = document.querySelectorAll(".reveal");
  reveals.forEach(function (el) {
    var d = el.getAttribute("data-delay");
    if (d) el.style.setProperty("--d", d);
  });
  if ("IntersectionObserver" in window && !reduceMotion) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) {
        if (e.isIntersecting) {
          e.target.classList.add("is-visible");
          io.unobserve(e.target);
        }
      });
    }, { threshold: 0.14, rootMargin: "0px 0px -8% 0px" });
    reveals.forEach(function (el) { io.observe(el); });
  } else {
    reveals.forEach(function (el) { el.classList.add("is-visible"); });
  }

  /* ---------- animated stat counters ---------- */
  function animateCount(el) {
    var target = parseFloat(el.getAttribute("data-count"));
    var suffix = el.getAttribute("data-suffix") || "";
    if (reduceMotion || target === 0) {
      el.textContent = target.toLocaleString() + suffix;
      return;
    }
    var dur = 1500, start = null;
    function step(ts) {
      if (!start) start = ts;
      var p = Math.min((ts - start) / dur, 1);
      var eased = 1 - Math.pow(1 - p, 3); // easeOutCubic
      var val = Math.round(target * eased);
      el.textContent = val.toLocaleString() + suffix;
      if (p < 1) requestAnimationFrame(step);
    }
    requestAnimationFrame(step);
  }
  var statNums = document.querySelectorAll(".stat__num");
  if ("IntersectionObserver" in window) {
    var statIO = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) {
        if (e.isIntersecting) { animateCount(e.target); statIO.unobserve(e.target); }
      });
    }, { threshold: 0.5 });
    statNums.forEach(function (el) { statIO.observe(el); });
  } else {
    statNums.forEach(animateCount);
  }

  /* ---------- the ratio fixer (chart interaction) ---------- */
  var chart = document.querySelector(".chart");
  var ratiobox = document.querySelector(".ratiobox");
  var fixBtn = document.getElementById("fixBtn");
  var ratioValue = document.getElementById("ratioValue");
  var ratioLabel = document.getElementById("ratioLabel");
  var ratioNote = document.getElementById("ratioNote");
  var fixed = false;

  function tweenRatio(from, to) {
    if (reduceMotion) { ratioValue.textContent = to.toFixed(2); return; }
    var dur = 900, start = null;
    function step(ts) {
      if (!start) start = ts;
      var p = Math.min((ts - start) / dur, 1);
      var eased = 1 - Math.pow(1 - p, 3);
      ratioValue.textContent = (from + (to - from) * eased).toFixed(2);
      if (p < 1) requestAnimationFrame(step);
    }
    requestAnimationFrame(step);
  }

  if (fixBtn) {
    fixBtn.addEventListener("click", function () {
      fixed = !fixed;
      chart.classList.toggle("is-fixed", fixed);
      ratiobox.classList.toggle("is-fixed", fixed);
      if (fixed) {
        tweenRatio(0.5, 1.0);
        ratioLabel.textContent = "eyes per leg · perfect balance";
        ratioNote.textContent = "Equality achieved. A flawless 4 eyes : 4 legs. Goosebumps.";
        fixBtn.innerHTML = '<span class="glasses-ico" aria-hidden="true">✓</span> Equality restored';
      } else {
        tweenRatio(1.0, 0.5);
        ratioLabel.textContent = "eyes per leg · critical deficit";
        ratioNote.textContent = "One tap fits a corrective pair. Watch the deficit vanish.";
        fixBtn.innerHTML = '<span class="glasses-ico" aria-hidden="true">👓</span> Give this horse glasses';
      }
    });
  }

  /* ---------- donate modal (it's a joke) ---------- */
  var modal = document.getElementById("donateModal");
  var modalTier = document.getElementById("modalTier");
  var lastFocus = null;

  function openModal(tier) {
    lastFocus = document.activeElement;
    modalTier.textContent = tier && tier.length ? tier : "the horses";
    modal.hidden = false;
    document.body.style.overflow = "hidden";
    var firstBtn = modal.querySelector("[data-close].btn");
    if (firstBtn) firstBtn.focus();
  }
  function closeModal() {
    modal.hidden = true;
    document.body.style.overflow = "";
    if (lastFocus) lastFocus.focus();
  }

  document.querySelectorAll("[data-donate]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      openModal(btn.getAttribute("data-donate"));
    });
  });
  modal.addEventListener("click", function (e) {
    if (e.target.hasAttribute("data-close")) closeModal();
  });
  document.addEventListener("keydown", function (e) {
    if (e.key === "Escape" && !modal.hidden) closeModal();
  });
})();
