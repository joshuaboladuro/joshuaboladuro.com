// Filters the list of models by name, publisher or licence, and by size.
(() => {
  const search = document.querySelector("#model-search");
  const count = document.querySelector("#model-count");
  const buttons = [...document.querySelectorAll("[data-size]")];
  const rows = [...document.querySelectorAll(".models tbody tr")];
  let size = "";

  const update = () => {
    const words = search.value.toLowerCase().split(/\s+/).filter(Boolean);
    let shown = 0;
    for (const row of rows) {
      const text = row.textContent.toLowerCase();
      const match = (!size || row.dataset.class === size) && words.every((word) => text.includes(word));
      row.hidden = !match;
      if (match) shown += 1;
    }
    count.textContent = shown === 1 ? "1 model" : `${shown} models`;
  };

  search.addEventListener("input", update);
  for (const button of buttons) {
    button.addEventListener("click", () => {
      size = button.dataset.size;
      for (const other of buttons) other.setAttribute("aria-pressed", other === button);
      update();
    });
  }
  document.querySelector(".find").hidden = false;
})();
