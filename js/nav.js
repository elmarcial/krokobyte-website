(function () {
  var box = document.getElementById("nav-toggle");
  var label = document.getElementById("menu-label");
  if (!box || !label) return;

  function sync() {
    label.setAttribute("aria-expanded", box.checked ? "true" : "false");
  }

  box.addEventListener("change", sync);

  document.addEventListener("keydown", function (event) {
    if (event.key === "Escape" && box.checked) {
      box.checked = false;
      sync();
      label.focus();
    }
  });

  sync();
})();
