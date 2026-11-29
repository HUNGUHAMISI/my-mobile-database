document.addEventListener("DOMContentLoaded", () => {
  const search = document.getElementById("studentSearch");
  const table = document.getElementById("studentTable");
  if (!search || !table) return;
  search.addEventListener("input", () => {
    const term = search.value.toLowerCase().trim();
    table.querySelectorAll("tbody tr").forEach(row => {
      row.hidden = !row.innerText.toLowerCase().includes(term);
    });
  });
});
