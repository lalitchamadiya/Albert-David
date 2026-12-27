// Albert David PIMS - Client-side UX & micro-interactions
document.addEventListener("DOMContentLoaded", function () {
    // Navbar elevated shadow on scroll
    const navbar = document.querySelector(".navbar-ad");
    if (navbar) {
        const updateNavbar = function () {
            navbar.classList.toggle("scrolled", window.scrollY > 12);
        };
        updateNavbar();
        window.addEventListener("scroll", updateNavbar, { passive: true });
    }

    // Floating animated toast notifications (pause on hover, auto-dismiss with progress bar)
    document.querySelectorAll(".ad-toast").forEach(function (toast) {
        const duration = parseInt(toast.dataset.toastDuration || "5000", 10);
        let remaining = duration;
        let startedAt = Date.now();
        let timerId = null;

        const dismiss = function () {
            if (toast.classList.contains("is-hiding")) return;
            toast.classList.add("is-hiding");
            setTimeout(function () {
                toast.remove();
            }, 280);
        };

        const schedule = function (ms) {
            startedAt = Date.now();
            timerId = setTimeout(dismiss, ms);
        };

        schedule(remaining);

        toast.addEventListener("mouseenter", function () {
            if (timerId) {
                clearTimeout(timerId);
                timerId = null;
                remaining = Math.max(400, remaining - (Date.now() - startedAt));
            }
        });

        toast.addEventListener("mouseleave", function () {
            if (!timerId && !toast.classList.contains("is-hiding")) {
                schedule(remaining);
            }
        });

        const closeBtn = toast.querySelector(".ad-toast-close");
        if (closeBtn) {
            closeBtn.addEventListener("click", function () {
                if (timerId) clearTimeout(timerId);
                dismiss();
            });
        }
    });

    // Enable Bootstrap client-side validation styling on marked forms
    document.querySelectorAll("form.needs-validation").forEach(function (form) {
        form.addEventListener("submit", function (event) {
            if (!form.checkValidity()) {
                event.preventDefault();
                event.stopPropagation();
            }
            form.classList.add("was-validated");
        });
    });

    // Subtle scroll-reveal animation for elements marked with .reveal
    const revealItems = document.querySelectorAll(".reveal");
    if (revealItems.length > 0 && "IntersectionObserver" in window) {
        const observer = new IntersectionObserver(
            function (entries, obs) {
                entries.forEach(function (entry) {
                    if (entry.isIntersecting) {
                        entry.target.classList.add("is-visible");
                        obs.unobserve(entry.target);
                    }
                });
            },
            { threshold: 0.12, rootMargin: "0px 0px -30px 0px" }
        );
        revealItems.forEach(function (el) {
            observer.observe(el);
        });
    } else {
        revealItems.forEach(function (el) {
            el.classList.add("is-visible");
        });
    }
});
