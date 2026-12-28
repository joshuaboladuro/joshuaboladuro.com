// Shows the thumbnail with one big play button, and brings in the normal controls once it plays.
(() => {
  const video = document.querySelector(".tour video");
  const button = document.querySelector(".tour button");
  if (!video || !button) return;

  video.controls = false;
  button.hidden = false;
  button.addEventListener("click", () => {
    button.hidden = true;
    video.controls = true;
    video.play();
    video.focus();
  });
  video.addEventListener("ended", () => {
    video.load();
    video.controls = false;
    button.hidden = false;
  });
})();
