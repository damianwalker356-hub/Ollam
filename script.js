document.getElementById("search-form").addEventListener("submit", (e) => {
  e.preventDefault();
  const q = document.getElementById("q").value.trim();
  if (!q) return;
  window.location.href = "https://duckduckgo.com/?q=" + encodeURIComponent(q);
});
