// static/js/schedule.js
document.addEventListener("DOMContentLoaded", function () {
    const openBtn = document.getElementById("openAddSession");
    const closeBtn = document.getElementById("closeAddSession");
    const modal = document.getElementById("addSessionModal");

    if (openBtn) {
        openBtn.addEventListener("click", function () {
            modal.classList.remove("hidden");
        });
    }
    if (closeBtn) {
        closeBtn.addEventListener("click", function () {
            modal.classList.add("hidden");
        });
    }

    // click outside modal to close
    modal.addEventListener("click", function (e) {
        if (e.target === modal) {
            modal.classList.add("hidden");
        }
    });
});

let deleteId = null;

function openDeleteModal(id) {
    deleteId = id;
    const modal = document.getElementById("deleteModal");
    modal.classList.remove("hidden");
    document.getElementById("confirmDeleteBtn").href = `/schedule/${id}/delete/`;
}

function closeDeleteModal() {
    deleteId = null;
    document.getElementById("deleteModal").classList.add("hidden");
}

<script>
    window.eventsData = {{ events_data| safe}};
</script>
