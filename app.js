document.querySelectorAll(".waitlist-form").forEach((form) => {
  const message = form.querySelector(".form-message");
  const button = form.querySelector("button");

  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    if (button.disabled) return;
    button.disabled = true;
    message.textContent = "Enviando…";
    message.className = "form-message";

    try {
      const response = await fetch(form.action, {
        method: "POST",
        headers: { Accept: "application/json", "Content-Type": "application/json" },
        body: JSON.stringify(Object.fromEntries(new FormData(form))),
      });
      const result = await response.json();
      if (!response.ok || result.success !== true) {
        throw new Error("Não foi possível enviar agora. Tente novamente.");
      }
      const icon = document.createElement("span");
      icon.className = "form-success-icon";
      icon.setAttribute("aria-hidden", "true");
      icon.textContent = "✓";

      const heading = document.createElement("strong");
      heading.textContent = "Inscrição confirmada!";
      const description = document.createElement("span");
      description.textContent = "Você entrou na lista de acesso antecipado do ChamaObra.";
      message.replaceChildren(icon, heading, description);
      message.classList.add("success");
      form.reset();
    } catch (error) {
      message.textContent = error instanceof SyntaxError || error instanceof TypeError
        ? "Não foi possível enviar agora. Tente novamente."
        : error.message;
      message.classList.add("error");
    } finally {
      button.disabled = false;
    }
  });
});

if ("IntersectionObserver" in window) {
  const revealObserver = new IntersectionObserver((entries, observer) => {
    for (const { target, isIntersecting } of entries) {
      if (!isIntersecting) continue;
      target.setAttribute("data-scroll-reveal", "visible");
      observer.unobserve(target);
    }
  }, { root: document, rootMargin: "0px 0px 48px 0px" });

  const offscreenBlocks = [...document.querySelectorAll("[data-scroll-reveal]")]
    .filter((block) => block.getBoundingClientRect().top >= window.innerHeight);

  for (const block of offscreenBlocks) {
    block.setAttribute("data-scroll-reveal", "pending");
    revealObserver.observe(block);
  }
}
