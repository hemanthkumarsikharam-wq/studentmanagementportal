document.querySelectorAll("[data-password-toggle]").forEach((button) => {
    button.addEventListener("click", () => {
        const password = document.getElementById(button.dataset.passwordToggle);
        if (!password) return;

        const showing = password.type === "password";
        password.type = showing ? "text" : "password";
        button.textContent = showing ? "Hide" : "Show";
        button.setAttribute("aria-label", showing ? "Hide password" : "Show password");
        button.setAttribute("aria-pressed", String(showing));
    });
});

document.querySelectorAll("[data-validate-form]").forEach((form) => {
    form.addEventListener("invalid", () => {
        form.classList.add("was-validated");
    }, true);

    form.addEventListener("submit", (event) => {
        form.classList.add("was-validated");
        if (!form.checkValidity()) {
            event.preventDefault();
            form.reportValidity();
        }
    });
});

const password = document.querySelector("#password[minlength]");
const passwordMeter = document.querySelector("[data-password-meter]");
const passwordLabel = document.querySelector("[data-password-label]");

if (password && passwordMeter && passwordLabel) {
    password.addEventListener("input", () => {
        const value = password.value;
        if (!value) {
            passwordMeter.removeAttribute("data-strength");
            passwordLabel.textContent = "Use at least 8 characters.";
            return;
        }

        const strength = [
            value.length >= 8,
            /[a-z]/.test(value) && /[A-Z]/.test(value),
            /\d/.test(value),
            /[^A-Za-z0-9]/.test(value),
        ].filter(Boolean).length;
        const labels = ["Add a little more variety.", "Getting there.", "Looking good.", "Strong password."];

        passwordMeter.dataset.strength = String(strength);
        passwordLabel.textContent = labels[strength - 1] || labels[0];
    });
}

const scoreRing = document.querySelector("[data-score-ring]");

if (scoreRing) {
    const score = Number(scoreRing.dataset.score);
    const progress = scoreRing.querySelector(".score-ring-progress");

    if (Number.isFinite(score) && progress) {
        const circumference = 2 * Math.PI * 48;
        progress.style.strokeDashoffset = String(circumference * (1 - Math.min(100, Math.max(0, score)) / 100));
    }
}

const copyButton = document.querySelector("[data-copy-id]");
const copyFeedback = document.querySelector("[data-copy-feedback]");

if (copyButton && copyFeedback) {
    copyButton.addEventListener("click", async () => {
        try {
            await navigator.clipboard.writeText(copyButton.dataset.copyId);
            copyFeedback.classList.remove("error");
            copyFeedback.textContent = "Copied!";
        } catch {
            copyFeedback.classList.add("error");
            copyFeedback.textContent = "Clipboard access unavailable.";
        }
    });
}
