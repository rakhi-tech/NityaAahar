/* =====================================
   NITYAAHAR - COMMON JAVASCRIPT
===================================== */

document.addEventListener("DOMContentLoaded", function () {

    const menuButton = document.getElementById(
        "mobile-menu-button"
    );

    const navigation = document.getElementById(
        "main-navigation"
    );

    if (menuButton && navigation) {

        menuButton.addEventListener("click", function () {

            const isOpen = navigation.classList.toggle(
                "is-open"
            );

            menuButton.setAttribute(
                "aria-expanded",
                String(isOpen)
            );

            menuButton.setAttribute(
                "aria-label",
                isOpen
                    ? "Close navigation menu"
                    : "Open navigation menu"
            );

        });

    }

});