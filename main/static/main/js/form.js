document.addEventListener("DOMContentLoaded", () => {
    const form = document.getElementById("contact-form");
    if (!form) {
        return;
    }

    const message = form.elements.namedItem("message");
    const error = document.getElementById("client-error");

    message.addEventListener("input", () => {
        error.textContent = "";
    });

    form.addEventListener("submit", (event) => {
        const title = form.elements.namedItem("title");
        if (title) title.classList.toggle("invalid", title.value.trim().length < 5);
        if (message.value.trim().length < 20) {
            event.preventDefault();
            error.textContent =
                "Описание проблемы должно содержать не менее 20 символов.";
            message.focus();
        }
    });
});
