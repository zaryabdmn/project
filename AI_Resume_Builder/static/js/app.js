(function () {
    const root = document.documentElement;
    const button = document.getElementById("themeToggle");
    const savedTheme = localStorage.getItem("resumeBuilderTheme") || "light";

    function applyTheme(theme) {
        root.setAttribute("data-theme", theme);
        if (button) {
            button.textContent = theme === "dark" ? "Light" : "Dark";
        }
    }

    applyTheme(savedTheme);

    if (button) {
        button.addEventListener("click", function () {
            const next = root.getAttribute("data-theme") === "dark" ? "light" : "dark";
            localStorage.setItem("resumeBuilderTheme", next);
            applyTheme(next);
        });
    }

    document.querySelectorAll("[data-bs-toggle='collapse']").forEach(function (toggle) {
        toggle.addEventListener("click", function () {
            const target = document.querySelector(toggle.getAttribute("data-bs-target"));
            if (target) {
                target.classList.toggle("show");
            }
        });
    });

    document.querySelectorAll("[data-bs-dismiss='alert']").forEach(function (closeButton) {
        closeButton.addEventListener("click", function () {
            const alert = closeButton.closest(".alert");
            if (alert) {
                alert.remove();
            }
        });
    });
})();
