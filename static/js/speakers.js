// speakers.js
document.addEventListener('DOMContentLoaded', () => {
    const createModal = document.getElementById('createModal');
    const openCreateBtn = document.getElementById('openCreateBtn');
    const closeCreateBtn = document.getElementById('closeCreateBtn');
    const cancelCreate = document.getElementById('cancelCreate');
    const createForm = document.getElementById('createSpeakerForm');
    const createErrors = document.getElementById('createErrors');

    const deleteModal = document.getElementById('deleteModal');
    const confirmDelete = document.getElementById('confirmDelete');
    const cancelDelete = document.getElementById('cancelDelete');
    let deletingId = null;

    // open/close modal
    function showCreate() { createModal.classList.remove('hidden'); }
    function hideCreate() { createModal.classList.add('hidden'); createErrors.innerHTML = ''; createForm.reset(); }

    openCreateBtn && openCreateBtn.addEventListener('click', showCreate);
    closeCreateBtn && closeCreateBtn.addEventListener('click', hideCreate);
    cancelCreate && cancelCreate.addEventListener('click', hideCreate);

    // create via AJAX
    createForm && createForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        createErrors.innerHTML = '';
        const formData = new FormData(createForm);

        // expertise multiple -> send multiple values
        // For Django, selecting multiple <select multiple> posts multiple keys with same name.
        try {
            const resp = await fetch(createForm.action, {
                method: 'POST',
                headers: { 'X-Requested-With': 'XMLHttpRequest' },
                body: formData,
                credentials: 'same-origin'
            });
            if (!resp.ok) {
                const err = await resp.json();
                let errHtml = '';
                if (err.errors) {
                    for (const [k, v] of Object.entries(err.errors)) {
                        errHtml += `<div><strong>${k}:</strong> ${v.join(', ')}</div>`;
                    }
                } else {
                    errHtml = 'Error creating speaker.';
                }
                createErrors.innerHTML = errHtml;
            } else {
                const data = await resp.json();
                // simple page reload to update list (safer); optionally we could inject card.
                location.reload();
            }
        } catch (err) {
            createErrors.innerHTML = 'Network error.';
            console.error(err);
        }
    });

    // search clear button
    const clearSearch = document.getElementById('clearSearch');
    if (clearSearch) {
        clearSearch.addEventListener('click', () => {
            const form = document.getElementById('searchForm');
            form.querySelector('input[name="q"]').value = '';
            form.submit();
        });
    }

    // delete flow
    document.querySelectorAll('.deleteBtn').forEach(btn => {
        btn.addEventListener('click', (e) => {
            deletingId = btn.dataset.id;
            deleteModal.classList.remove('hidden');
        });
    });

    cancelDelete && cancelDelete.addEventListener('click', () => {
        deletingId = null;
        deleteModal.classList.add('hidden');
    });

    confirmDelete && confirmDelete.addEventListener('click', async () => {
        if (!deletingId) return;
        try {
            const resp = await fetch(`/events/speakers/${deletingId}/delete/`, {
                method: 'POST',
                headers: { 'X-Requested-With': 'XMLHttpRequest', 'X-CSRFToken': getCookie('csrftoken') },
                credentials: 'same-origin'
            });
            if (!resp.ok) {
                alert('Could not delete (server error).');
            } else {
                // remove card or reload
                location.reload();
            }
        } catch (err) {
            alert('Network error.');
            console.error(err);
        }
    });

    // helper to get csrftoken cookie
    function getCookie(name) {
        const value = `; ${document.cookie}`;
        const parts = value.split(`; ${name}=`);
        if (parts.length === 2) return parts.pop().split(';').shift();
    }
});

document.addEventListener("DOMContentLoaded", () => {
    const eventSelect = document.getElementById("id_event");
    const dateInput = document.getElementById("id_date");
    const capacityInput = document.getElementById("id_capacity");
    const locationInput = document.getElementById("id_location");
    const startInput = document.getElementById("id_start_time");
    const endInput = document.getElementById("id_end_time");

    const eventsData = window.scheduleEventsData || {};

    function autofillFromEvent() {
        const id = eventSelect.value;
        if (!id || !eventsData[id]) return;

        const ev = eventsData[id];

        dateInput.value = ev.date;
        capacityInput.value = ev.capacity;
        locationInput.value = ev.location;

        // to enforce min times
        startInput.min = ev.start_time;
        endInput.min = ev.start_time;
        endInput.max = ev.end_time;
    }

    if (eventSelect) {
        eventSelect.addEventListener("change", autofillFromEvent);
        autofillFromEvent(); // initial call
    }
});


