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

  // 5. Home page circuit board: the power switch (SW1) lights the LEDs.
  //    It switches itself on once after the page loads, then it's yours to flip.
  const board = document.getElementById("board");
  if (board) {
    const btn = board.querySelector(".power-btn");
    const setPower = (on) => {
      board.classList.toggle("powered", on);
      btn.setAttribute("aria-pressed", on);
      btn.setAttribute("aria-label", on ? "Switch the board off" : "Switch the board on");
    };
    btn.addEventListener("click", () => setPower(!board.classList.contains("powered")));
    const reduced = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    setTimeout(() => setPower(true), reduced ? 0 : 900);
  }

  // 5b. Ohm's law lab on the home page.
  //     Current through the LED: I = (V - 2 V) / R. A red LED burns out above ~30 mA.
  const lab = document.getElementById("ohm-lab");
  if (lab) {
    const $ = (id) => document.getElementById(id);
    const vIn = $("ohm-v"), rIn = $("ohm-r"), replace = $("ohm-replace");
    const status = $("ohm-status"), flow = $("ohm-flow"), glow = $("ohm-glow");
    const lens = lab.querySelector(".lens");
    let burnt = false;

    const say = (text, kind) => { status.textContent = text; status.className = `lab-status ${kind}`; };

    const update = () => {
      const V = Number(vIn.value), R = Number(rIn.value);
      $("ohm-v-out").textContent = $("ohm-v-text").textContent = `${V.toFixed(1)} V`;
      $("ohm-r-out").textContent = $("ohm-r-text").textContent = `${R} Ω`;

      const mA = V > 2 ? ((V - 2) / R) * 1000 : 0;
      if (mA > 30 && !burnt) {
        burnt = true;
        lab.classList.add("burnt");
        replace.hidden = false;
      }
      const shown = burnt ? 0 : mA;
      $("ohm-i").textContent = `${shown.toFixed(1)} mA`;
      glow.style.opacity = Math.min(1, shown / 20);
      // The LED lens goes from dark red (off) to bright red as the current rises.
      const k = Math.min(1, shown / 12);
      lens.style.fill = shown > 0 ? `rgb(${Math.round(90 + 165 * k)}, ${Math.round(40 + 60 * k)}, ${Math.round(36 + 50 * k)})` : "";
      flow.style.opacity = shown > 0 ? 1 : 0;
      flow.style.animationDuration = shown > 0 ? `${Math.max(0.25, 8 / shown)}s` : "0s";

      if (burnt) say("Too much current! Above 30 mA the LED burned out. Raise the resistance, then replace the LED.", "bad");
      else if (mA === 0) say("Below 2 V the LED can't turn on, so no current flows.", "");
      else if (mA < 5) say("A small current. The LED glows dimly.", "ok");
      else if (mA <= 20) say("Safe. The LED glows brightly, within its 20 mA rating.", "ok");
      else say("Over the LED's 20 mA rating. Very bright, but it won't last long.", "warn");
    };

    vIn.addEventListener("input", update);
    rIn.addEventListener("input", update);
    replace.addEventListener("click", () => {
      burnt = false;
      lab.classList.remove("burnt");
      replace.hidden = true;
      update();
      if (burnt) {
        const mA = ((Number(vIn.value) - 2) / Number(rIn.value)) * 1000;
        say(`The new LED burned out too: ${mA.toFixed(0)} mA is still over 30 mA. Raise the resistance first.`, "bad");
      }
    });
    update();
  }

  // 5c. "How it works": click the switch to close the circuit and light the lamp.
  const schematic = document.getElementById("schematic");
  if (schematic) {
    const sw = schematic.querySelector(".sw-toggle");
    const hint = schematic.querySelector(".sw-hint");
    const setClosed = (on) => {
      schematic.classList.toggle("closed", on);
      sw.setAttribute("aria-pressed", on);
      sw.setAttribute("aria-label", on ? "Open the switch" : "Close the switch");
      hint.textContent = on ? "Circuit closed. The lamp is lit. Click again to open it." : "Click the switch to close the circuit.";
    };
    sw.addEventListener("click", () => setClosed(!schematic.classList.contains("closed")));
  }

  // 5d. Logic gates on forms: each input LED lights when its field is valid.
  const checks = {
    email: (el) => /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(el.value.trim()),
    filled: (el) => el.value.length > 0,
    match: (el, other) => el.value.length >= 8 && other && el.value === other.value,
    bkash: (el) => /^01[3-9]\d{8}$/.test(el.value.replace(/[\s-]/g, "").replace(/^\+?88/, "")),
    trx: (el) => /^[A-Za-z0-9]{8,12}$/.test(el.value.trim()),
  };
  document.querySelectorAll(".gate").forEach((gate) => {
    const a = document.querySelector(gate.dataset.a);
    const b = document.querySelector(gate.dataset.b);
    const bMatch = gate.dataset.bMatch ? document.querySelector(gate.dataset.bMatch) : null;
    const text = gate.querySelector(".gate-text");
    if (!a || !b) return;
    const update = () => {
      const aOn = checks[gate.dataset.aCheck](a);
      const bOn = checks[gate.dataset.bCheck](b, bMatch);
      gate.querySelector(".in-a").classList.toggle("a-on", aOn);
      gate.querySelector(".in-b").classList.toggle("b-on", bOn);
      gate.classList.toggle("ready", aOn && bOn);
      text.textContent = aOn && bOn ? gate.dataset.ready : gate.dataset.wait;
    };
    [a, b, bMatch].forEach((el) => el && el.addEventListener("input", update));
    update();
  });

  // 5e. 404 page: close the open circuit.
  document.getElementById("fix-circuit")?.addEventListener("click", (e) => {
    const fixed = document.getElementById("open-circuit").classList.toggle("fixed");
    e.currentTarget.textContent = fixed ? "Open the circuit" : "Close the circuit";
  });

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
