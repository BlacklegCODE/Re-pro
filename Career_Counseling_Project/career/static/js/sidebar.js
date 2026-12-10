document.addEventListener("DOMContentLoaded", function () {
    const toggleBtn = document.getElementById("menuToggle");
    const closeBtn = document.getElementById("sidebarClose");
    const backdrop = document.getElementById("sidebarBackdrop");
    const navLinks = document.querySelectorAll(".sidebar-nav .nav-link");
    const themeToggle = document.getElementById("themeToggle");
    const themeIcon = document.getElementById("themeIcon");

    function isMobile() {
        return window.innerWidth < 992;
    }

    function toggleSidebar() {
        if (isMobile()) {
            document.body.classList.toggle("sidebar-mobile-open");
        } else {
            document.body.classList.toggle("sidebar-collapsed");
        }
    }

    function closeMobileSidebar() {
        document.body.classList.remove("sidebar-mobile-open");
    }

    if (toggleBtn) toggleBtn.addEventListener("click", toggleSidebar);
    if (closeBtn) closeBtn.addEventListener("click", closeMobileSidebar);
    if (backdrop) backdrop.addEventListener("click", closeMobileSidebar);

    // Day / Night Mode Switcher
    function syncThemeIcon(theme) {
        if (!themeIcon) return;
        themeIcon.classList.remove("fa-sun", "fa-moon");
        themeIcon.classList.add(theme === "dark" ? "fa-sun" : "fa-moon");
    }

    const currentTheme = document.documentElement.getAttribute("data-bs-theme") || "dark";
    syncThemeIcon(currentTheme);

    if (themeToggle) {
        themeToggle.addEventListener("click", () => {
            const active = document.documentElement.getAttribute("data-bs-theme");
            const next = active === "dark" ? "light" : "dark";
            document.documentElement.setAttribute("data-bs-theme", next);
            localStorage.setItem("cc-theme", next);
            syncThemeIcon(next);
        });
    }

    // Highlight active route cleanly
    const currentPath = window.location.pathname;
    navLinks.forEach((link) => {
        const href = link.getAttribute("href");
        if (href && (currentPath === href || (href !== "/" && currentPath.startsWith(href)))) {
            link.classList.add("active");
        }

        link.addEventListener("click", () => {
            if (isMobile()) closeMobileSidebar();
        });
    });
});
