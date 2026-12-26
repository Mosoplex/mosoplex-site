// Mosoplex site script. Plain JavaScript, no build step.
// 1) Fill in CONTACT before launch. Empty values show a "coming soon" note.
const CONTACT = {
  email: "mosoplexllc@gmail.com",
  phone: "",        // e.g. "(713) 555-0100"
  bookingUrl: "",   // e.g. a calendar booking link
  formEndpoint: ""  // e.g. a form service URL that accepts a JSON POST
};

// ---------- Contact details ----------
function fillContact(root) {
  root.querySelectorAll("[data-contact]").forEach((el) => {
    const parts = [];
    if (CONTACT.email) parts.push(`Email <a href="mailto:${CONTACT.email}">${CONTACT.email}</a>`);
    if (CONTACT.phone) parts.push(`Call <a href="tel:${CONTACT.phone.replace(/[^0-9+]/g, "")}">${CONTACT.phone}</a>`);
    if (CONTACT.bookingUrl) parts.push(`<a href="${CONTACT.bookingUrl}">Pick a time on our calendar</a>`);
    el.innerHTML = parts.length ? parts.join(" · ") : "Our phone number, email address and booking calendar will be listed here at launch.";
  });
}

// ---------- Contact form ----------
function initContactForm(root) {
  const form = root.querySelector("#contact-form");
  if (!form) return;
  const msg = root.querySelector("#contact-msg");
  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    const data = Object.fromEntries(new FormData(form).entries());
    msg.hidden = false;
    if (!data.name || !data.email) { msg.textContent = "Add your name and email so we can reply."; return; }
    if (CONTACT.formEndpoint) {
      try {
        const r = await fetch(CONTACT.formEndpoint, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(data) });
        if (!r.ok) throw new Error(r.status);
        msg.textContent = "Thanks. We have your note and will reply within one business day.";
        form.reset();
      } catch (err) {
        msg.textContent = "Your note did not send. Check your connection and try again.";
      }
    } else if (CONTACT.email) {
      const body = encodeURIComponent(Object.entries(data).map(([k, v]) => `${k}: ${v}`).join("\n"));
      msg.innerHTML = `This form opens your email app. <a href="mailto:${CONTACT.email}?subject=Mosoplex%20inquiry&body=${body}">Send this note by email</a>.`;
    } else {
      msg.textContent = "This form is not connected yet, so your note was not sent. It will work once the site launches.";
    }
  });
}

// ---------- Workflow filter ----------
function initFilter(root) {
  const chips = root.querySelectorAll(".chip[data-filter]");
  if (!chips.length) return;
  const items = root.querySelectorAll("[data-dept]");
  chips.forEach((chip) => chip.addEventListener("click", () => {
    chips.forEach((c) => c.setAttribute("aria-pressed", String(c === chip)));
    const f = chip.dataset.filter;
    items.forEach((it) => { it.hidden = !(f === "all" || it.dataset.dept === f); });
  }));
}

// ---------- Readiness check ----------
const RESULTS = [
  { max: 6, title: "Start with training",
    text: "Your team is early with AI. A shared starting point will pay back fastest: hands-on training on your own tasks and a one-page AI use policy.",
    link: "training.html", cta: "See AI Training" },
  { max: 11, title: "Start with a workflow audit",
    text: "People are using AI, but it is not yet built into how the work gets done. An audit ranks your workflows by hours saved so the first build is the right one.",
    link: "services.html", cta: "See AI Services" },
  { max: 16, title: "You are ready for an embedded engineer",
    text: "You have clear repeat work, usable data and an owner for the project. An engineer on site can start building in the first month.",
    link: "embedded-engineer.html", cta: "See the Embedded Engineer" }
];
function initQuiz(root) {
  const form = root.querySelector("#readiness-form");
  if (!form) return;
  const out = root.querySelector("#readiness-result");
  form.addEventListener("submit", (e) => {
    e.preventDefault();
    const groups = [...form.querySelectorAll("fieldset")];
    let score = 0, missing = 0;
    groups.forEach((g) => {
      const c = g.querySelector("input:checked");
      if (c) score += Number(c.value); else missing++;
    });
    out.hidden = false;
    if (missing) { out.innerHTML = `<p>Answer the remaining ${missing} question${missing > 1 ? "s" : ""} to see your result.</p>`; return; }
    const max = groups.length * 2;
    const r = RESULTS.find((x) => score <= x.max) || RESULTS[RESULTS.length - 1];
    out.innerHTML = `<div class="stack"><p class="label">Your score: ${score} of ${max}</p>
      <div class="meter" role="img" aria-label="Score ${score} of ${max}"><span style="width:${Math.round((score / max) * 100)}%"></span></div>
      <h2>${r.title}</h2><p class="measure">${r.text}</p>
      <div class="btn-row"><a class="btn" href="${r.link}">${r.cta}</a><a class="btn ghost" href="contact.html">Talk it through with us</a></div>
      <p class="note">This check is a rough guide based on your own answers. It is not an assessment of your business.</p></div>`;
    out.scrollIntoView({ behavior: "smooth", block: "nearest" });
  });
}

// ---------- Navigation ----------
function markNav() {
  const here = (document.body.dataset.page || "index") + ".html";
  document.querySelectorAll(".nav a").forEach((a) => {
    if (a.getAttribute("href") === here) a.setAttribute("aria-current", "page"); else a.removeAttribute("aria-current");
  });
}
// Label table cells with their column heading so phones can stack them.
function labelTables(root) {
  root.querySelectorAll("table").forEach((t) => {
    const heads = [...t.querySelectorAll("thead th")].map((th) => th.textContent.trim());
    t.querySelectorAll("tbody tr").forEach((tr) => [...tr.children].forEach((td, i) => { if (heads[i]) td.dataset.label = heads[i]; }));
  });
}
function initPage(root) { labelTables(root);  fillContact(root); initContactForm(root); initFilter(root); initQuiz(root); markNav(); }

// ---------- Dark and light theme ----------
// Dark is the default. The choice is remembered in this browser; a small script
// in each page's head applies it before the page is drawn.
function initTheme() {
  const btn = document.querySelector(".theme-btn"), root = document.documentElement;
  if (!btn) return;
  const paint = () => {
    const light = root.dataset.siteTheme === "light";
    btn.setAttribute("aria-label", light ? "Switch to dark theme" : "Switch to light theme");
    btn.title = btn.getAttribute("aria-label");
    const bar = document.querySelector('meta[name="theme-color"]');
    if (bar) bar.content = light ? "#fcfbf8" : "#151714";
  };
  btn.addEventListener("click", () => {
    const next = root.dataset.siteTheme === "light" ? "dark" : "light";
    if (next === "light") root.dataset.siteTheme = "light"; else delete root.dataset.siteTheme;
    try { localStorage.setItem("mosoplex-theme", next); } catch (e) {}
    paint();
  });
  paint();
}

document.addEventListener("DOMContentLoaded", () => {
  initTheme();
  const btn = document.querySelector(".menu-btn"), nav = document.querySelector(".nav");
  if (btn) btn.addEventListener("click", () => { const o = nav.classList.toggle("open"); btn.setAttribute("aria-expanded", String(o)); });
  initPage(document);

  // Inside a preview frame, page-to-page links may not navigate. There we load
  // the next page ourselves and swap the main content. On a normal web host
  // this block does nothing and links work as ordinary links.
  let framed = false;
  try { framed = window.self !== window.top; } catch (e) { framed = true; }
  if (!framed) return;
  const main = document.querySelector("main");
  async function show(file, push) {
    try {
      const r = await fetch(file);
      if (!r.ok) throw new Error(r.status);
      const doc = new DOMParser().parseFromString(await r.text(), "text/html");
      main.innerHTML = doc.querySelector("main").innerHTML;
      document.title = doc.title;
      document.body.dataset.page = file.replace(/\.html$/, "");
      nav.classList.remove("open");
      initPage(main);
      window.scrollTo(0, 0);
      if (push) { try { location.hash = file === "index.html" ? "" : file.replace(/\.html$/, ""); } catch (e) {} }
    } catch (err) { /* leave the current page in place */ }
  }
  document.addEventListener("click", (e) => {
    const a = e.target.closest("a[href]");
    if (!a) return;
    const href = a.getAttribute("href");
    if (!/^[a-z0-9-]+\.html$/.test(href)) return;
    e.preventDefault();
    show(href, true);
  });
  const fromHash = () => { const h = location.hash.replace("#", ""); if (h === document.body.dataset.page) return; if (/^[a-z0-9-]+$/.test(h)) show(h + ".html", false); else if (!h && document.body.dataset.page !== "index") show("index.html", false); };
  window.addEventListener("hashchange", fromHash);
  if (location.hash.length > 1) fromHash();
});
