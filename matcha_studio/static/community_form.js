document.addEventListener("DOMContentLoaded", function () {
  const addButton = document.getElementById("add-ingredient");
  const rows = document.getElementById("ingredient-rows");
  const template = document.getElementById("ingredient-row-template");

  if (!addButton || !rows || !template) return;

  addButton.addEventListener("click", function () {
    rows.appendChild(template.content.cloneNode(true));
  });
});
