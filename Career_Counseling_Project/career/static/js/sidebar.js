document.addEventListener("DOMContentLoaded", function () {
    const toggleBtn = document.getElementById("menuToggle");
    const closeBtn = document.getElementById("sidebarClose");
    const backdrop = document.getElementById("sidebarBackdrop");
    const navLinks = document.querySelectorAll(".sidebar-nav .nav-link");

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

    if (toggleBtn) {
        toggleBtn.addEventListener("click", toggleSidebar);
    }

    if (closeBtn) {
        closeBtn.addEventListener("click", closeMobileSidebar);
    }

    if (backdrop) {
        backdrop.addEventListener("click", closeMobileSidebar);
    }

    // Highlight active route cleanly
    const currentPath = window.location.pathname;
    navLinks.forEach((link) => {
        const href = link.getAttribute("href");
        if (href && (currentPath === href || (href !== "/" && currentPath.startsWith(href)))) {
            link.classList.add("active");
        }

        link.addEventListener("click", () => {
            if (isMobile()) {
                closeMobileSidebar();
            }
        });
    });
});
