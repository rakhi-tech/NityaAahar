/* =====================================
   NITYAAHAR USER PORTAL JAVASCRIPT
===================================== */

document.addEventListener("DOMContentLoaded", function () {

    const menuButton = document.getElementById("mobile-menu-button");
    const navigation = document.getElementById("main-navigation");

    // Stop if the shared navigation elements are unavailable.
    if (!menuButton || !navigation) {
        return;
    }

    // Close mobile navigation after clicking a navigation link.
    const navigationLinks = navigation.querySelectorAll("a");

    navigationLinks.forEach(function (link) {

        link.addEventListener("click", function () {

            navigation.classList.remove("is-open");

            menuButton.setAttribute("aria-expanded", "false");

            menuButton.setAttribute(
                "aria-label",
                "Open navigation menu"
            );

        });

    });

});