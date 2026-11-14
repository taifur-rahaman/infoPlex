// InfoPlex — small, plain JavaScript for interactivity. No frameworks.
document.documentElement.classList.add("js");

document.addEventListener("DOMContentLoaded", () => {
  // 1. Navbar: add a background once the page is scrolled
  const nav = document.querySelector(".nav");
  const onScroll = () => nav && nav.classList.toggle("scrolled", window.scrollY > 10);
  onScroll();
  window.addEventListener("scroll", onScroll, { passive: true });

  // 2. Mobile menu button
  document.querySelector(".nav-toggle")?.addEventListener("click", (e) => {
    const open = nav.classList.toggle("open");
    e.currentTarget.setAttribute("aria-expanded", open);
  });

  // 3. Account dropdown (opens on click, closes when clicking elsewhere)
  document.querySelectorAll(".dropdown").forEach((dd) => {
    dd.querySelector("button").addEventListener("click", (e) => {
      e.stopPropagation();
      const open = dd.classList.toggle("open");
      e.currentTarget.setAttribute("aria-expanded", open);
    });
  });
  document.addEventListener("click", () => {
    document.querySelectorAll(".dropdown.open").forEach((dd) => dd.classList.remove("open"));
  });

  // 4. Toast messages: close button + disappear after 6 seconds
  document.querySelectorAll(".toast").forEach((toast) => {
    const close = () => {
      toast.classList.add("hide");
      setTimeout(() => toast.remove(), 300);
    };
    toast.querySelector("button")?.addEventListener("click", close);
    setTimeout(close, 6000);
  });

  // 5. Fade elements in as they scroll into view
  const revealer = new IntersectionObserver((entries) => {
    entries.forEach((entry) => {
      if (entry.isIntersecting) {
        entry.target.classList.add("visible");
        revealer.unobserve(entry.target);
      }
    });
  }, { threshold: 0.12 });
  document.querySelectorAll(".reveal").forEach((el) => revealer.observe(el));

  // 6. "Copy" buttons, e.g. the bKash number on checkout
  document.querySelectorAll("[data-copy]").forEach((btn) => {
    btn.addEventListener("click", async () => {
      try {
        await navigator.clipboard.writeText(btn.dataset.copy);
        const label = btn.innerHTML;
        btn.textContent = "Copied ✓";
        setTimeout(() => (btn.innerHTML = label), 1800);
      } catch {
        /* clipboard not available — the number is visible anyway */
      }
    });
  });

  // 7. Quiz countdown timer: submits the quiz automatically at 0
  const timer = document.querySelector("[data-timer]");
  if (timer) {
    const form = document.getElementById(timer.dataset.form);
    const output = timer.querySelector("span");
    const end = Date.now() + Number(timer.dataset.timer) * 1000;
    const tick = () => {
      const left = Math.max(0, Math.round((end - Date.now()) / 1000));
      const m = String(Math.floor(left / 60)).padStart(2, "0");
      const s = String(left % 60).padStart(2, "0");
      output.textContent = `${m}:${s}`;
      timer.classList.toggle("low", left <= 30);
      if (left === 0) {
        clearInterval(interval);
        form.submit();
      }
    };
    const interval = setInterval(tick, 1000);
    tick();
  }

  // 8. Quiz: show how many questions are answered
  const quizForm = document.getElementById("quiz-form");
  const answered = document.querySelector("[data-answered]");
  if (quizForm && answered) {
    const update = () => {
      const names = new Set([...quizForm.querySelectorAll("input:checked")].map((i) => i.name));
      answered.textContent = names.size;
    };
    quizForm.addEventListener("change", update);
    update();
  }
});
