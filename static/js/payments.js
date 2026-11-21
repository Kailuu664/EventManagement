function openPromoModal() {
    const modal = document.getElementById("promoModal");
    if (modal) {
        modal.style.display = "flex";
    }
}

function closePromoModal() {
    const modal = document.getElementById("promoModal");
    if (modal) {
        modal.style.display = "none";
    }
}

/* ------------------------------
   TAB SWITCHING
--------------------------------*/
document.addEventListener("DOMContentLoaded", () => {
    const tabButtons = document.querySelectorAll(".tab-btn");
    const tabContents = document.querySelectorAll(".tab-content");

    tabButtons.forEach(btn => {
        btn.addEventListener("click", () => {
            const tab = btn.dataset.tab;

            tabButtons.forEach(b => b.classList.remove("active"));
            tabContents.forEach(c => c.classList.remove("active"));

            btn.classList.add("active");
            document.getElementById(tab).classList.add("active");
        });
    });
});

/* ------------------------------
   MODAL
--------------------------------*/
function openTransactionModal() {
    document.getElementById("transactionModal").style.display = "flex";
}
function closeTransactionModal() {
    document.getElementById("transactionModal").style.display = "none";
}

/* ------------------------------
   USER → TICKET AJAX FILTERING
--------------------------------*/
const userSelect = document.getElementById("userSelect");
const ticketSelect = document.getElementById("ticketSelect");
const eventDisplay = document.getElementById("eventDisplay");

userSelect.addEventListener("change", function () {
    const userId = this.value;

    ticketSelect.innerHTML = `<option value="">Loading...</option>`;
    eventDisplay.value = "";

    fetch(`/payments/get-user-tickets/${userId}/`)
        .then(res => res.json())
        .then(data => {
            ticketSelect.innerHTML = "";

            if (data.tickets.length === 0) {
                ticketSelect.innerHTML = `<option value="">No available tickets</option>`;
                return;
            }

            data.tickets.forEach(t => {
                const opt = document.createElement("option");
                opt.value = t.id;
                opt.dataset.event = t.event;
                opt.dataset.eventid = t.event_id;
                opt.dataset.price = t.price;
                opt.textContent = t.label;

                ticketSelect.appendChild(opt);
            });

            updateTicketEvent();
        });
});

/* ------------------------------
   TICKET → EVENT AUTO FILL
--------------------------------*/
ticketSelect.addEventListener("change", updateTicketEvent);

function updateTicketEvent() {
    const sel = ticketSelect.options[ticketSelect.selectedIndex];
    eventDisplay.value = sel ? (sel.dataset.event || "") : "";
}
