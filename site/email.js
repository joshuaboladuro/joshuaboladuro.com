// On a computer with no mail app set up, an email link opens an empty window.
// So there it copies the address instead and offers Gmail or the mail app. Phones open the mail app as usual.
(() => {
  if (!matchMedia("(hover: hover) and (pointer: fine)").matches) return;

  document.addEventListener("click", async (event) => {
    const link = event.target.closest('a[href^="mailto:"]:not([data-app])');
    if (!link) return;
    event.preventDefault();

    const address = link.href.slice(7);
    let copied = true;
    try { await navigator.clipboard.writeText(address); } catch { copied = false; }

    document.querySelector(".mailnote")?.remove();
    const note = document.createElement("span");
    note.className = "mailnote";
    note.setAttribute("role", "status");
    link.after(note);
    note.innerHTML =
      `${copied ? "Email address copied." : `Email ${address}`} Write in ` +
      `<a href="https://mail.google.com/mail/?view=cm&fs=1&to=${address}" target="_blank" rel="noopener">Gmail</a> or ` +
      `<a href="mailto:${address}" data-app>your email app</a>.`;
  });
})();
