
/* =====================================================
   CAMPUSCONNECT - MAIN JAVASCRIPT FILE
   =====================================================

   Features:
   1. Show / Hide Password
   2. Confirm Before Deleting Events
   3. Confirm Before Cancelling Registration
   4. Mobile Navigation Menu
   5. Form Validation
   6. Automatically Hide Notifications
   7. Prevent Double Form Submission
   8. Smooth Scrolling

===================================================== */


/* Wait until the HTML page is loaded */

document.addEventListener("DOMContentLoaded", function () {

    console.log("CampusConnect JavaScript loaded successfully!");

    /* =================================================
       1. SHOW / HIDE PASSWORD
    ================================================= */

    const passwordFields = document.querySelectorAll(
        'input[type="password"]'
    );

    passwordFields.forEach(function (passwordInput) {

        // Avoid adding the button more than once.
        if (passwordInput.dataset.toggleAdded === "true") {
            return;
        }

        passwordInput.dataset.toggleAdded = "true";

        const wrapper = document.createElement("div");

        wrapper.style.position = "relative";
        wrapper.style.display = "flex";
        wrapper.style.alignItems = "center";

        passwordInput.parentNode.insertBefore(
            wrapper,
            passwordInput
        );

        wrapper.appendChild(passwordInput);

        const toggleButton = document.createElement("button");

        toggleButton.type = "button";
        toggleButton.textContent = "Show";
        toggleButton.setAttribute(
            "aria-label",
            "Show password"
        );

        toggleButton.style.marginLeft = "8px";
        toggleButton.style.padding = "8px 12px";
        toggleButton.style.cursor = "pointer";
        toggleButton.style.border = "1px solid #8b70d6";
        toggleButton.style.borderRadius = "7px";
        toggleButton.style.background = "#21183a";
        toggleButton.style.color = "#ffffff";

        wrapper.appendChild(toggleButton);

        toggleButton.addEventListener("click", function () {

            if (passwordInput.type === "password") {

                passwordInput.type = "text";
                toggleButton.textContent = "Hide";
                toggleButton.setAttribute(
                    "aria-label",
                    "Hide password"
                );

            } else {

                passwordInput.type = "password";
                toggleButton.textContent = "Show";
                toggleButton.setAttribute(
                    "aria-label",
                    "Show password"
                );

            }

        });

    });


    /* =================================================
       2. CONFIRM BEFORE DELETING EVENTS
    ================================================= */

    document.querySelectorAll("a[href]").forEach(function (link) {

        const linkAddress = link.getAttribute("href") || "";

        if (linkAddress.includes("/admin/events/delete/")) {

            link.addEventListener("click", function (event) {

                const answer = confirm(
                    "Are you sure you want to delete this event? This action cannot be undone."
                );

                if (!answer) {
                    event.preventDefault();
                }

            });

        }

    });


    /* =================================================
       3. CONFIRM BEFORE CANCELLING REGISTRATION
    ================================================= */

    document.querySelectorAll("a[href]").forEach(function (link) {

        const linkAddress = link.getAttribute("href") || "";

        if (linkAddress.includes("/cancel-registration/")) {

            link.addEventListener("click", function (event) {

                const answer = confirm(
                    "Are you sure you want to cancel this event registration?"
                );

                if (!answer) {
                    event.preventDefault();
                }

            });

        }

    });


    /* =================================================
       4. MOBILE NAVIGATION MENU
    ================================================= */

    const navbar = document.querySelector(".navbar");

    if (navbar) {

        const navigation = navbar.querySelector("nav");

        if (navigation) {

            const menuButton = document.createElement("button");

            menuButton.type = "button";
            menuButton.textContent = "☰";
            menuButton.className = "mobile-menu-button";

            menuButton.setAttribute(
                "aria-label",
                "Toggle navigation menu"
            );

            menuButton.setAttribute(
                "aria-expanded",
                "false"
            );

            menuButton.style.display = "none";
            menuButton.style.background = "#21183a";
            menuButton.style.color = "#ffffff";
            menuButton.style.border = "1px solid #8b70d6";
            menuButton.style.borderRadius = "8px";
            menuButton.style.padding = "8px 13px";
            menuButton.style.fontSize = "22px";
            menuButton.style.cursor = "pointer";

            navbar.insertBefore(
                menuButton,
                navigation
            );

            const mobileStyle = document.createElement("style");

            mobileStyle.textContent = `
                @media (max-width: 768px) {

                    .navbar {
                        flex-wrap: wrap;
                    }

                    .mobile-menu-button {
                        display: block !important;
                    }

                    .navbar nav {
                        display: none !important;
                        width: 100%;
                        flex-direction: column;
                        align-items: flex-start;
                        gap: 15px;
                        padding: 15px 0;
                    }

                    .navbar nav.mobile-menu-open {
                        display: flex !important;
                    }

                }
            `;

            document.head.appendChild(mobileStyle);

            menuButton.addEventListener("click", function () {

                const isOpen = navigation.classList.toggle(
                    "mobile-menu-open"
                );

                menuButton.setAttribute(
                    "aria-expanded",
                    isOpen
                );

                menuButton.textContent = isOpen ? "✕" : "☰";

            });

            navigation.querySelectorAll("a").forEach(function (link) {

                link.addEventListener("click", function () {

                    navigation.classList.remove(
                        "mobile-menu-open"
                    );

                    menuButton.setAttribute(
                        "aria-expanded",
                        "false"
                    );

                    menuButton.textContent = "☰";

                });

            });

        }

    }


    /* =================================================
       5. FORM VALIDATION
    ================================================= */

    const forms = document.querySelectorAll("form");

    forms.forEach(function (form) {

        form.addEventListener("submit", function (event) {

            if (!form.checkValidity()) {

                event.preventDefault();
                form.reportValidity();

            }

        });

    });


    /* =================================================
       6. AUTOMATICALLY HIDE NOTIFICATION MESSAGES
    ================================================= */

    const notificationMessages = document.querySelectorAll(
        ".message, .alert, .flash-message"
    );

    notificationMessages.forEach(function (message) {

        setTimeout(function () {

            message.style.transition = "opacity 0.5s ease";
            message.style.opacity = "0";

            setTimeout(function () {

                message.remove();

            }, 500);

        }, 4000);

    });


    /* =================================================
       7. PREVENT DOUBLE FORM SUBMISSION
    ================================================= */

    forms.forEach(function (form) {

        form.addEventListener("submit", function () {

            if (!form.checkValidity()) {
                return;
            }

            const submitButton = form.querySelector(
                'button[type="submit"], input[type="submit"]'
            );

            if (submitButton) {

                // Do not change search or filter buttons.
                if (
                    form.classList.contains("event-filters")
                ) {
                    return;
                }

                submitButton.disabled = true;

                if (submitButton.tagName === "BUTTON") {
                    submitButton.textContent = "Please wait...";
                }

            }

        });

    });


    /* =================================================
       8. SMOOTH SCROLLING
    ================================================= */

    document.querySelectorAll('a[href^="#"]').forEach(function (link) {

        link.addEventListener("click", function (event) {

            const targetId = link.getAttribute("href");

            if (!targetId || targetId === "#") {
                return;
            }

            const targetElement = document.querySelector(targetId);

            if (targetElement) {

                event.preventDefault();

                targetElement.scrollIntoView({
                    behavior: "smooth",
                    block: "start"
                });

            }

        });

    });

});
