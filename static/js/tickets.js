document.addEventListener("DOMContentLoaded", () => {
    const searchInput = document.getElementById("ticketSearch");

    if (searchInput) {
        searchInput.addEventListener("input", () => {
            const params = new URLSearchParams(window.location.search);
            params.set("q", searchInput.value);
            window.history.replaceState({}, "", `${location.pathname}?${params}`);
        });
    }
});
document.addEventListener("DOMContentLoaded", () => {

    // OPEN/CLOSE MODAL
    const modal = document.getElementById("generateModal");
    const openBtn = document.getElementById("openGenerateModal");
    const closeBtn = document.getElementById("closeGenerateModal");

    openBtn.addEventListener("click", () => modal.style.display = "flex");
    closeBtn.addEventListener("click", () => modal.style.display = "none");

    // AUTO PRICE UPDATE
    const ticketTypeSelect = document.getElementById("ticketTypeSelect");
    const priceInput = document.getElementById("ticketPrice");

    ticketTypeSelect.addEventListener("change", function () {
        const selected = this.options[this.selectedIndex];
        const price = selected.getAttribute("data-price");
        priceInput.value = price ? "₱" + price : "";
    });

});
