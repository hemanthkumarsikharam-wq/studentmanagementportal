document.querySelectorAll("[data-password-toggle]").forEach((button) => {
    button.addEventListener("click", () => {
        const password = document.getElementById(button.dataset.passwordToggle);
        const showing = password.type === "password";
        password.type = showing ? "text" : "password";
        button.textContent = showing ? "Hide" : "Show";
        button.setAttribute("aria-label", showing ? "Hide password" : "Show password");
    });
});
