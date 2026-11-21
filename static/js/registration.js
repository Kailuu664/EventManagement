document.addEventListener("DOMContentLoaded", () => {

    // ==== DOM ELEMENTS ====
    const newRegBtn = document.getElementById("newRegBtn");
    const modalBackdrop = document.getElementById("modalBackdrop");
    const closeModal = document.getElementById("closeModal");
    const userSelect = document.getElementById("userSelect");
    const ticketSelect = document.getElementById("ticketSelect");
    const eventInfo = document.getElementById("eventInfo");
    const ticketType = document.getElementById("ticketType");
    const eventDate = document.getElementById("eventDate");
    const createRegForm = document.getElementById("createRegForm");
    const amountInput = document.getElementById("amountInput");
    const formError = document.getElementById("formError");
    const cancelBtn = document.getElementById("cancelBtn");
    const exportBtn = document.getElementById("exportBtn");
    const searchInput = document.getElementById("searchInput");
    const statusButtons = document.querySelectorAll("[data-filter]");

    // ==== FILTERING STATE ====
    let REGISTRATIONS_DATA = [];
    let CURRENT_FILTER = "all";
    let CURRENT_SEARCH = "";

    // ==== OPEN MODAL ====
    newRegBtn.addEventListener("click", async () => {
        formError.style.display = "none";
        modalBackdrop.style.display = "flex";

        await loadUsers();

        ticketSelect.innerHTML = '<option value="">Select ticket</option>';
        eventInfo.value = "";
        ticketType.value = "";
        eventDate.value = "";
        amountInput.value = 0;
    });

    closeModal.addEventListener("click", () => modalBackdrop.style.display = "none");
    cancelBtn.addEventListener("click", () => modalBackdrop.style.display = "none");

    // ==== EXPORT PLACEHOLDER ====
    exportBtn.addEventListener("click", () => {
        alert("Export functionality not implemented yet.");
    });

    // ==== LOAD USERS ====
    async function loadUsers() {
        const res = await fetch(API_USERS_URL);
        if (!res.ok) return;
        const data = await res.json();

        userSelect.innerHTML = '<option value="">Select user</option>';
        data.forEach(u => {
            const opt = document.createElement("option");
            opt.value = u.id;
            opt.textContent = `${u.username} — ${u.email}`;
            userSelect.appendChild(opt);
        });
    }

    // ==== USER SELECTED → LOAD THEIR TICKETS ====
    userSelect.addEventListener("change", async () => {
        const uid = userSelect.value;

        ticketSelect.innerHTML = '<option value="">Select ticket</option>';
        eventInfo.value = "";
        ticketType.value = "";
        eventDate.value = "";
        amountInput.value = 0;

        if (!uid) return;

        const res = await fetch(API_USER_TICKETS_URL + "?user_id=" + uid);
        if (!res.ok) return;
        const data = await res.json();

        data.forEach(t => {
            const opt = document.createElement("option");
            opt.value = t.id;
            opt.textContent = `${t.event_title} — ${t.ticket_type} (₱${t.price})`;
            opt.dataset.eventTitle = t.event_title;
            opt.dataset.ticketType = t.ticket_type;
            opt.dataset.eventDate = t.event_date;
            opt.dataset.price = t.price;
            ticketSelect.appendChild(opt);
        });
    });

    // ==== TICKET SELECTED → FILL EVENT + PRICE ====
    ticketSelect.addEventListener("change", () => {
        const sel = ticketSelect.selectedOptions[0];
        if (!sel || !sel.value) {
            eventInfo.value = "";
            ticketType.value = "";
            eventDate.value = "";
            amountInput.value = 0;
            return;
        }
        eventInfo.value = sel.dataset.eventTitle;
        ticketType.value = sel.dataset.ticketType;
        eventDate.value = sel.dataset.eventDate;
        amountInput.value = sel.dataset.price || 0;
    });

    // ==== CREATE REGISTRATION ====
    createRegForm.addEventListener("submit", async (e) => {
        e.preventDefault();
        formError.style.display = "none";

        const user_id = userSelect.value;
        const ticket_id = ticketSelect.value;
        const amount = amountInput.value;

        if (!user_id) return showError("Please select a user.");
        if (!ticket_id) return showError("Please select a ticket.");
        if (!amount || parseFloat(amount) < 0) return showError("Please enter a valid amount.");

        const csrfToken = document.querySelector('[name=csrfmiddlewaretoken]').value;
        const payload = { user_id, ticket_id, amount };

        const res = await fetch(API_CREATE_REGISTRATION_URL, {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
                "X-CSRFToken": csrfToken
            },
            body: JSON.stringify(payload)
        });

        const data = await res.json();
        if (!res.ok) {
            showError(data.error || "Failed to create registration");
            return;
        }

        modalBackdrop.style.display = "none";
        await loadRegistrations();
    });

    function showError(msg) {
        formError.textContent = msg;
        formError.style.display = "block";
    }

    // ==== LOAD REGISTRATIONS FROM SERVER ====
    async function loadRegistrations() {
        const res = await fetch(API_REGISTRATIONS_LIST_URL);
        if (!res.ok) return;
        REGISTRATIONS_DATA = await res.json();
        renderRegistrationsTable();
    }

    // ==== RENDER TABLE (AFTER FILTER + SEARCH) ====
    function renderRegistrationsTable() {
        const tbody = document.getElementById("regsTbody");
        tbody.innerHTML = "";

        let filtered = REGISTRATIONS_DATA.filter(r => {

            // SEARCH FILTER
            if (CURRENT_SEARCH !== "") {
                const term = CURRENT_SEARCH.toLowerCase();
                const combined = `${r.user_username} ${r.user_email} ${r.event_title}`.toLowerCase();
                if (!combined.includes(term)) return false;
            }

            // STATUS FILTER
            if (CURRENT_FILTER !== "all" && r.status !== CURRENT_FILTER)
                return false;

            return true;
        });

        filtered.forEach(r => {
            const tr = document.createElement("tr");
            tr.innerHTML = `
                <td>${r.user_username}<div class="small-muted">${r.user_email}</div></td>
                <td>${r.event_title}</td>
                <td>${r.event_date}</td>
                <td>${r.ticket_type}</td>
                <td><span class="badge">${r.status}</span></td>
                <td>₱${r.amount}</td>
                <td>${r.registration_date}</td>
            `;
            tbody.appendChild(tr);
        });

        updateStats();
    }

    // ==== UPDATE DASHBOARD COUNTERS ====
    function updateStats() {
        let total = 0, confirmed = 0, pending = 0, cancelled = 0;

        REGISTRATIONS_DATA.forEach(r => {
            total++;
            if (r.status === "confirmed") confirmed++;
            if (r.status === "pending") pending++;
            if (r.status === "cancelled") cancelled++;
        });

        document.getElementById("statTotal").textContent = total;
        document.getElementById("statConfirmed").textContent = confirmed;
        document.getElementById("statPending").textContent = pending;
        document.getElementById("statCancelled").textContent = cancelled;
    }

    // ==== SEARCH BAR ====
    searchInput.addEventListener("input", (e) => {
        document.getElementById("searchBtn").addEventListener("click", () => {
            CURRENT_SEARCH = searchInput.value.trim().toLowerCase();
            renderRegistrationsTable();
        });
        CURRENT_SEARCH = e.target.value.trim().toLowerCase();
        renderRegistrationsTable();
    });

    // ==== STATUS FILTER BUTTONS ====
    // status filter buttons
    statusButtons.forEach(btn => {
        btn.addEventListener("click", () => {

            // remove active state from all
            statusButtons.forEach(b => b.classList.remove("active"));

            // activate clicked button
            btn.classList.add("active");

            // update filter value
            CURRENT_FILTER = btn.dataset.filter;

            // re-render table
            renderRegistrationsTable();
        });
    });


    // ==== INITIAL LOAD ====
    loadRegistrations();
});
