// Turns the table of models into pages to swipe through, so the pages always match the list.
(() => {
  const guide = document.querySelector("[data-guide]");
  const rows = [...document.querySelectorAll(".models tbody tr")];
  const ROOM = 88; // Space for the list on one page, in the same units as the row heights in blog.css.

  const make = (name, text, tag = "div") => {
    const element = document.createElement(tag);
    element.className = name;
    element.textContent = text ?? "";
    return element;
  };

  const models = rows.map((row) => {
    const [name, size, use, licence] = row.cells;
    const link = name.firstElementChild;
    return {
      name: link.textContent,
      url: link.href,
      publisher: name.querySelector("small").firstChild.textContent,
      isNew: !!name.querySelector("mark"),
      kind: row.dataset.class,
      size: size.firstChild.textContent,
      active: size.querySelector("small").textContent.split(", ")[1],
      about: [use.firstChild.textContent, licence.textContent, use.querySelector("small").textContent].join(" · "),
    };
  });

  const line = (model) => {
    const row = make("m");
    const name = make("", "", "span");
    const title = make("", model.name, model.url ? "a" : "b");
    if (model.url) title.href = model.url;
    name.append(title, make("", model.about, "small"));
    const size = make("size", model.size);
    if (model.active) size.append(make("", model.active, "small"));
    row.append(name, make(model.kind, model.kind, "i"), size);
    return row;
  };

  // Fills pages with models under a heading for each publisher. A titled set is short, so it names the publisher on each line instead.
  const pagesOf = (list, title) => {
    const pages = [];
    let page;
    let last;
    for (const model of list) {
      const heading = !title && model.publisher !== last ? 8.2 : 0;
      if (!page || page.used + heading + 9.4 > ROOM) {
        page = { used: 0, rows: [], names: [] };
        pages.push(page);
        if (!title) {
          page.rows.push(make("pub", model.publisher + (heading ? "" : ", continued")));
          page.used += 8.2;
        }
        page.names.push(model.publisher);
      } else if (heading) {
        page.rows.push(make("pub", model.publisher));
        page.used += heading;
        page.names.push(model.publisher);
      }
      page.rows.push(line(title ? { ...model, about: `${model.publisher} · ${model.about}` } : model));
      page.used += 9.4;
      last = model.publisher;
    }
    return pages.map(({ rows: content, names }) => {
      const top = make("top");
      const small = make("", "", "small");
      small.append(make("", "Open-weight language models", "span"), make("", guide.dataset.guide, "span"));
      top.append(small, make("", title ?? (names.length > 1 ? `${names[0]} to ${names.at(-1)}` : names[0]), "b"));
      const body = make("list");
      body.append(...content);
      return [top, body];
    });
  };

  const front = () => {
    const numbers = make("n");
    for (const [count, label] of [[models.length, "models"], [new Set(models.map((m) => m.publisher)).size, "publishers"]]) {
      const box = make("");
      box.append(make("", count, "strong"), label);
      numbers.append(box);
    }
    return [
      make("", `Updated ${guide.dataset.guide}`, "em"),
      make("", "Open-weight language models", "b"),
      make("", "Swipe through every model, with its size, licence and what it's for.", "p"),
      numbers,
    ];
  };

  const added = models.filter((model) => model.isNew);
  const pages = [front(), ...(added.length ? pagesOf(added, "New since November") : []), ...pagesOf(models)];
  const slides = make("slides");
  slides.tabIndex = 0;
  slides.setAttribute("role", "region");
  slides.setAttribute("aria-label", "The guide, page by page");
  pages.forEach((content, index) => {
    const slide = make(index ? "slide" : "slide front");
    const inner = make("");
    const foot = make("foot");
    foot.append(make("", `${index + 1} / ${pages.length}`, "span"), make("", "Joshua Boladuro, AI Engineer", "span"));
    inner.append(...content, foot);
    slide.append(inner);
    slides.append(slide);
  });

  const turn = make("turn");
  const back = make("", "←", "button");
  const next = make("", "→", "button");
  const place = make("", "", "output");
  back.type = next.type = "button";
  back.setAttribute("aria-label", "Previous page");
  next.setAttribute("aria-label", "Next page");
  turn.append(back, place, next);
  guide.append(slides, turn);
  guide.hidden = false;

  const step = () => slides.children[1].offsetLeft - slides.children[0].offsetLeft;
  const atEnd = () => slides.scrollLeft + slides.clientWidth >= slides.scrollWidth - 4;
  const update = () => {
    const page = atEnd() ? pages.length : Math.round(slides.scrollLeft / step()) + 1;
    place.textContent = `${page} / ${pages.length}`;
    back.disabled = slides.scrollLeft < 4;
    next.disabled = atEnd();
  };
  const smooth = matchMedia("(prefers-reduced-motion:reduce)").matches ? "auto" : "smooth";
  const move = (by) => slides.scrollTo({ left: (Math.round(slides.scrollLeft / step()) + by) * step(), behavior: smooth });
  back.addEventListener("click", () => move(-1));
  next.addEventListener("click", () => move(1));
  slides.addEventListener("scroll", update, { passive: true });
  addEventListener("resize", update);
  update();
})();
