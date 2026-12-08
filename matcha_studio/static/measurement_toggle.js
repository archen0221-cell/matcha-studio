document.addEventListener("DOMContentLoaded", function () {
  const controls = document.querySelectorAll("[data-measurement-mode]");
  if (!controls.length) return;

  controls.forEach(function (control) {
    control.addEventListener("click", function () {
      const mode = control.dataset.measurementMode;
      const originalVisible = mode === "original";
      document.querySelectorAll(".measurement-original").forEach(function (value) {
        value.hidden = !originalVisible;
      });
      document.querySelectorAll(".measurement-grams").forEach(function (value) {
        value.hidden = originalVisible;
      });
      controls.forEach(function (button) {
        const selected = button === control;
        button.setAttribute("aria-pressed", String(selected));
        button.classList.toggle("button-secondary", !selected);
      });
    });
  });
});
