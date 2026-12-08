document.addEventListener("DOMContentLoaded", () => {
    setTimeout(() => document.querySelectorAll(".alert-dismissible").forEach(el => el.classList.remove("show")), 4000);
});
