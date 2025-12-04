// static/script.js → VERSIÓN 100% FUNCIONAL (corregida)
document.addEventListener("DOMContentLoaded", () => {
  function animateCounter(element, target, duration = 1500) {
    let start = 0;
    const increment = target / (duration / 16);
    const timer = setInterval(() => {
      start += increment;
      if (start >= target) {
        element.textContent = target;
        clearInterval(timer);
      } else {
        element.textContent = Math.floor(start);
      }
    }, 16);
  }

  function loadStats() {
    fetch("/stats")
      .then((r) => {
        if (!r.ok) throw new Error("Error HTTP " + r.status);
        return r.json();
      })
      .then((data) => {
        console.log("Estadísticas recibidas:", data); // ← abre F12 y verás esto

        const usersEl = document.getElementById("total-users");
        const booksEl = document.getElementById("total-books");
        const loansEl = document.getElementById("loans-today");

        if (usersEl) animateCounter(usersEl, data.users || 0);
        if (booksEl) animateCounter(booksEl, data.books || 0);
        if (loansEl) animateCounter(loansEl, data.loans_today || 0);
      })
      .catch((err) => {
        console.error("Error cargando /stats:", err);
      });
  }

  // CARGAR ESTADÍSTICAS SOLO SI ESTAMOS EN EL DASHBOARD
  if (document.getElementById("total-users")) {
    loadStats();
    setInterval(loadStats, 8000); // actualiza cada 8 segundos
  }

  // Mensajes flash desaparecen
  document.querySelectorAll(".alert").forEach((alert) => {
    setTimeout(() => {
      alert.style.opacity = "0";
      setTimeout(() => alert.remove(), 700);
    }, 4000);
  });

  // Ripple effect
  document.querySelectorAll(".btn-primary, .action-card").forEach((btn) => {
    btn.addEventListener("click", function (e) {
      let ripple = document.createElement("span");
      ripple.classList.add("ripple");
      this.appendChild(ripple);
      let x = e.clientX - e.target.offsetLeft;
      let y = e.clientY - e.target.offsetTop;
      ripple.style.left = x + "px";
      ripple.style.top = y + "px";
      setTimeout(() => ripple.remove(), 600);
    });
  });

  // Hover tarjetas
  document.querySelectorAll(".action-card").forEach((card) => {
    card.addEventListener(
      "mouseenter",
      () => (card.style.transform = "translateY(-10px)")
    );
    card.addEventListener("mouseleave", () => (card.style.transform = ""));
  });
});

// Ripple CSS
const style = document.createElement("style");
style.textContent = `
  .ripple {
    position: absolute;
    border-radius: 50%;
    background: rgba(255,255,255,0.6);
    transform: scale(0);
    animation: ripple 0.6s linear;
    pointer-events: none;
  }
  @keyframes ripple { to { transform: scale(4); opacity: 0; } }
`;
document.head.appendChild(style);
