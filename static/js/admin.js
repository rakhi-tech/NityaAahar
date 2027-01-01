
/* NityaAahar - Tiffin Collection Status Filter */
document.addEventListener("DOMContentLoaded", function () {
    const filterButtons = document.querySelectorAll("[data-tiffin-filter]");
    const collectionRows = document.querySelectorAll("[data-tiffin-status]");

    filterButtons.forEach(function (button) {
        button.addEventListener("click", function () {
            const selectedStatus = button.dataset.tiffinFilter;

            filterButtons.forEach(function (item) {
                item.classList.remove("active");
            });

            button.classList.add("active");

            collectionRows.forEach(function (row) {
                const rowStatus = row.dataset.tiffinStatus;

                row.hidden = (
                    selectedStatus !== "ALL" &&
                    rowStatus !== selectedStatus
                );
            });
        });
    });
});
