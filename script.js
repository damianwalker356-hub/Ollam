const sid = crypto.randomUUID();

document.getElementById("search-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const input = document.getElementById("q");
  const q = input.value.trim();
  if (!q) return;
  input.value = "";
  const out = document.getElementById("answer");
  out.textContent += `\nYou: ${q}\nOllam: ...`;
  try {
    const res = await fetch("/api/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ q, sid }),
    });
    const data = await res.json();
    out.textContent = out.textContent.replace(/Ollam: \.\.\.$/, "Ollam: " + (data.answer || data.error));
  } catch (err) {
    out.textContent = out.textContent.replace(/Ollam: \.\.\.$/, "Ollam: [server error: " + err.message + "]");
  }
});
