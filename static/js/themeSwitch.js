document.addEventListener("DOMContentLoaded", () => {
    const themeSelector = document.getElementById("themeSelector");

    function applyTheme(mode) {
        if (mode === "light") {
            document.documentElement.classList.remove("dark-mode");
            document.documentElement.classList.add("light-mode");
        } else if (mode === "dark") {
            document.documentElement.classList.remove("light-mode");
            document.documentElement.classList.add("dark-mode");
        } else {
            document.documentElement.classList.remove("light-mode", "dark-mode");
        }
    }

    // Load saved theme
    const savedTheme = localStorage.getItem("theme-mode") || "system";
    themeSelector.value = savedTheme;
    applyTheme(savedTheme);

    // On change
    themeSelector.addEventListener("change", function () {
        localStorage.setItem("theme-mode", this.value);
        applyTheme(this.value);
    });

    // Auto update when system changes (if system mode)
    window.matchMedia("(prefers-color-scheme: dark)").addEventListener("change", () => {
        const current = localStorage.getItem("theme-mode");
        if (current === "system") applyTheme("system");
    });
});
