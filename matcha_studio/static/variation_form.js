document.addEventListener("DOMContentLoaded", function () {
  const addButton = document.getElementById("add-variation-ingredient");
  const rows = document.getElementById("variation-ingredient-rows");
  const template = document.getElementById("variation-ingredient-row-template");

  if (!addButton || !rows || !template) return;

  addButton.addEventListener("click", function () {
    rows.appendChild(template.content.cloneNode(true));
  });

  rows.addEventListener("click", function (event) {
    const removeButton = event.target.closest("[data-remove-ingredient]");
    if (removeButton) removeButton.closest(".ingredient-row").remove();
  });
});
