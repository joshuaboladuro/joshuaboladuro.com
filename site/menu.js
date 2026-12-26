// Gives the menu a white background once the page has moved, so it stays readable over the content.
(() => {
  const theme = document.querySelector('meta[name="theme-color"]');
  const atTop = theme?.content;
  const update = () => {
    const scrolled = scrollY > 24;
    document.documentElement.classList.toggle("scrolled", scrolled);
    if (theme) theme.content = scrolled ? "#ffffff" : atTop;
  };
  addEventListener("scroll", update, { passive: true });
  update();
})();
