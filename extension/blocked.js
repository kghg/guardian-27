const q = new URLSearchParams(location.search);
document.getElementById("why").textContent = q.get("r") || "";
document.getElementById("back").addEventListener("click", () => {
  if (history.length > 1) history.back(); else location.href = "about:blank";
});
