const form = document.querySelector("#preview");
const statusLine = document.querySelector("#status");
const claims = document.querySelector("#claims");
form.addEventListener("submit", async event => {
  event.preventDefault();
  claims.replaceChildren();
  form.querySelector("button").disabled = true;
  statusLine.textContent = "Checking your message…";
  try {
    const session = await (await fetch("/api/session")).json();
    const response = await fetch("/api/v4/inspect", {
      method: "POST",
      headers: {"Content-Type": "application/json", "X-Workspace-Token": session.token},
      body: JSON.stringify({message: document.querySelector("#message").value})
    });
    if (!response.ok) throw new Error("Could not inspect this message.");
    const result = await response.json();
    for (const claim of result.claims) {
      const item = document.createElement("li");
      item.textContent = claim.kind + " · " + claim.text + " [" + claim.start + ", " + claim.end + ")";
      claims.append(item);
    }
    statusLine.textContent = result.claims.length + " possible memories found.";
  } catch (error) {
    statusLine.textContent = error.message;
  } finally {
    form.querySelector("button").disabled = false;
  }
});
