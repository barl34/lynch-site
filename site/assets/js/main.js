/* ==========================================================================
   David Lynch: a school project
   Two small features:
     1. Fade the page in once it has loaded.
     2. Filmography: filter by type and sort by year.
   ========================================================================== */

(function () {
  "use strict";

  /* 1. Page fade-in ------------------------------------------------------ */
  // The ".js" class lets CSS hide <main> only when scripts are running,
  // so the page stays readable if JavaScript is unavailable.
  document.documentElement.classList.add("js");

  window.addEventListener("DOMContentLoaded", function () {
    // requestAnimationFrame makes sure the transition actually plays
    requestAnimationFrame(function () {
      document.documentElement.classList.add("is-ready");
    });
  });

  /* 2. Filmography filter and sort -------------------------------------- */
  var list = document.getElementById("film-list");
  if (!list) return; // Not the filmography page

  var filterButtons = document.querySelectorAll("[data-filter]");
  var sortButton = document.getElementById("sort-toggle");
  var status = document.getElementById("film-status");

  var currentFilter = "all";
  var sortAscending = true;

  // Show or hide entries depending on the chosen type
  function applyFilter() {
    var items = list.querySelectorAll(".film");
    var visible = 0;

    items.forEach(function (item) {
      var matches = currentFilter === "all" || item.dataset.type === currentFilter;
      item.hidden = !matches;
      if (matches) visible += 1;
    });

    filterButtons.forEach(function (btn) {
      btn.setAttribute("aria-pressed", String(btn.dataset.filter === currentFilter));
    });

    // Polite announcement for screen reader users
    if (status) {
      status.textContent = "Showing " + visible + " " + (visible === 1 ? "entry" : "entries") + ".";
    }
  }

  // Reorder the list by its data-year attribute
  function applySort() {
    var items = Array.prototype.slice.call(list.querySelectorAll(".film"));

    items.sort(function (a, b) {
      var diff = Number(a.dataset.year) - Number(b.dataset.year);
      // Keep a stable, predictable order for entries from the same year
      if (diff === 0) return a.dataset.order - b.dataset.order;
      return sortAscending ? diff : -diff;
    });

    items.forEach(function (item) {
      list.appendChild(item);
    });

    if (sortButton) {
      sortButton.textContent = sortAscending ? "Sort: oldest first" : "Sort: newest first";
    }
  }

  filterButtons.forEach(function (btn) {
    btn.addEventListener("click", function () {
      currentFilter = btn.dataset.filter;
      applyFilter();
    });
  });

  if (sortButton) {
    sortButton.addEventListener("click", function () {
      sortAscending = !sortAscending;
      applySort();
    });
  }

  // Initial state
  applySort();
  applyFilter();
})();