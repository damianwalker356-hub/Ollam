const sid = crypto.randomUUID();

document.getElementById("search-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const input = document.getElementById("q");
  const q = input.value.trim();
  if (!q) return;
  input.value = "";
  const out = document.getElementById("answer");
  out.textContent += `\nYou: ${q}\nAI: ...`;
  const res = await fetch("/api/chat", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ q, sid }),
  });
  const data = await res.json();
  out.textContent = out.textContent.replace(/AI: \.\.\.$/, "AI: " + (data.answer || data.error));
});
