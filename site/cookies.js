// The only cookies on this site come from LinkedIn, when one of its posts is shown on a page.
(() => {
  const KEY = "cookie-choice";
  const API = "https://myfbatysgjkilmtdhoed.supabase.co/rest/v1/jb_cookie_choices";
  const PUBLIC_KEY = "sb_publishable_pata8g429s6-jAtqFD4-5A_BTNF3ahJ";

  const saved = () => {
    try { return localStorage.getItem(KEY); } catch { return null; }
  };

  const showPosts = () => {
    for (const box of document.querySelectorAll("[data-embed]")) {
      const frame = document.createElement("iframe");
      frame.src = box.dataset.embed;
      frame.title = "The LinkedIn post";
      frame.loading = "lazy";
      frame.allowFullscreen = true;
      box.replaceChildren(frame);
      box.removeAttribute("data-embed");
    }
  };

  const banner = document.createElement("section");
  banner.className = "ck";
  banner.hidden = true;
  banner.setAttribute("aria-label", "Cookies");
  banner.innerHTML =
    '<p>Can I use cookies? They let you see my LinkedIn posts on this site, and nothing else. <a href="/cookies/">More about cookies</a></p>' +
    '<div><button type="button" data-choice="accepted">Accept cookies</button><button type="button" data-choice="rejected">Reject cookies</button></div>';
  document.body.append(banner);

  banner.addEventListener("click", ({ target }) => {
    const choice = target.dataset.choice;
    if (!choice) return;
    const before = saved();
    try { localStorage.setItem(KEY, choice); } catch { /* The choice lasts for this page only. */ }
    banner.hidden = true;
    fetch(API, {
      method: "POST",
      keepalive: true,
      headers: { apikey: PUBLIC_KEY, "Content-Type": "application/json", Prefer: "return=minimal" },
      body: JSON.stringify({ choice }),
    }).catch(() => {});
    if (choice === "accepted") showPosts();
    else if (before === "accepted") location.reload();
  });

  document.addEventListener("click", ({ target }) => {
    if (target.closest("[data-cookies]")) banner.hidden = false;
    if (target.closest("[data-show-post]")) showPosts();
  });

  if (saved() === "accepted") showPosts();
  else if (!saved()) {
    // On a phone the banner would cover the CV button, so it waits for the first scroll.
    if (innerWidth > 600 || !document.querySelector(".hero")) banner.hidden = false;
    else addEventListener("scroll", () => { banner.hidden = !!saved(); }, { once: true, passive: true });
  }
})();
