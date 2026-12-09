document.addEventListener("DOMContentLoaded", function () {
  var toggleBtn = document.querySelector('button.navbar-toggle[aria-label="Mobile menu"]');
  var nav = document.getElementById("main-navigation");

  if (toggleBtn && nav) {
    toggleBtn.addEventListener("click", function () {
      var isOpen = nav.classList.toggle("in");
      toggleBtn.classList.toggle("collapsed", !isOpen);
      toggleBtn.setAttribute("aria-expanded", isOpen ? "true" : "false");
    });
  }

  document.querySelectorAll(".dropdown-toggle").forEach(function (trigger) {
    trigger.addEventListener("click", function (event) {
      event.preventDefault();
      var parent = trigger.closest("li");
      if (!parent) return;
      var isOpen = parent.classList.toggle("open");
      trigger.setAttribute("aria-expanded", isOpen ? "true" : "false");
    });
  });

  var searchIcon = document.querySelector("form.search .search-icon");
  if (searchIcon) {
    searchIcon.addEventListener("click", function (event) {
      event.preventDefault();
      var form = searchIcon.closest("form");
      if (form) form.submit();
    });
  }
});
