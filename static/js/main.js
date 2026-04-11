document.addEventListener("DOMContentLoaded", function () {
  document.querySelectorAll(".alert-dismissible").forEach(function (alert) {
    setTimeout(function () {
      var bsAlert = bootstrap.Alert.getOrCreateInstance(alert);
      bsAlert.close();
    }, 5000);
  });

  function normPath(p) {
    if (!p || p === "/") return "/";
    return p.replace(/\/+$/, "");
  }

  var cur = normPath(window.location.pathname);
  document.querySelectorAll(".app-bottom-nav__item[href]").forEach(function (link) {
    try {
      var u = new URL(link.getAttribute("href"), window.location.origin);
      var p = normPath(u.pathname);
      if (p === "/" && cur === "/") {
        link.classList.add("is-active");
      } else if (p !== "/" && (cur === p || cur.startsWith(p + "/"))) {
        link.classList.add("is-active");
      }
    } catch (e) {
      /* ignore */
    }
  });
});
