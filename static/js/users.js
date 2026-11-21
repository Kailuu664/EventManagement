// users.js - handles opening modals, populating edit form, and delete confirmations.

document.addEventListener("DOMContentLoaded", function () {
    const modal = document.getElementById("user-modal");
    const form = document.getElementById("user-form");
    const modalTitle = document.getElementById("modal-title");
    const openCreate = document.getElementById("open-create-modal");
    const closeModal = document.getElementById("close-modal");
    const modalCancel = document.getElementById("modal-cancel");
    const formUserId = document.getElementById("form-user-id");
    const submitBtn = document.getElementById("modal-submit");

    const csrf = document.querySelector('input[name="csrfmiddlewaretoken"]').value;

    function openModal() {
        modal.setAttribute("aria-hidden", "false");
    }
    function closeModalFn() {
        modal.setAttribute("aria-hidden", "true");
        form.reset();
        formUserId.value = "";
        // reset selects etc
    }

    openCreate.addEventListener("click", function () {
        modalTitle.textContent = "Create User";
        form.action = window.location.pathname + "create/"; // relative
        formUserId.value = "";
        openModal();
    });

    closeModal.addEventListener("click", closeModalFn);
    modalCancel.addEventListener("click", closeModalFn);

    // Edit buttons
    document.querySelectorAll(".edit-btn").forEach(function (btn) {
        btn.addEventListener("click", function () {
            const uid = btn.dataset.userId;
            fetch(`${uid}/get/`)
                .then(r => r.json())
                .then(data => {

                    modalTitle.textContent = "Edit User";
                    form.action = `${uid}/edit/`;

                    document.getElementById("username").value = data.username;
                    document.getElementById("email").value = data.email;
                    document.getElementById("first_name").value = data.first_name;
                    document.getElementById("last_name").value = data.last_name;
                    document.getElementById("contact").value = data.contact;
                    document.getElementById("role").value = data.role;

                    // FIX: correctly set checkbox
                    document.getElementById("status").checked = data.status === true;

                    formUserId.value = data.id;
                    openModal();
                });
        });
    });

    // DELETE logic
    const deleteModal = document.getElementById("confirm-delete-modal");
    const deleteMessage = document.getElementById("delete-message");
    const deleteForm = document.getElementById("delete-form");
    const closeDelete = document.getElementById("close-delete-modal");
    const deleteCancel = document.getElementById("delete-cancel");

    function openDelete() { deleteModal.setAttribute("aria-hidden", "false"); }
    function closeDeleteFn() { deleteModal.setAttribute("aria-hidden", "true"); deleteForm.action = ""; }

    document.querySelectorAll(".delete-btn").forEach(function (btn) {
        btn.addEventListener("click", function () {
            const uid = btn.dataset.userId;
            const username = btn.dataset.username || "";
            if (!uid) return;
            // Prevent deleting yourself (front-end check)
            const currentUser = document.querySelector("body").dataset.currentUser;
            if (currentUser && currentUser == String(uid)) {
                alert("You cannot delete your own account.");
                return;
            }
            deleteMessage.textContent = `Are you sure you want to delete user "${username}"? This action cannot be undone.`;
            deleteForm.action = `${uid}/delete/`;
            openDelete();
        });
    });

    closeDelete.addEventListener("click", closeDeleteFn);
    deleteCancel.addEventListener("click", closeDeleteFn);

    // Ensure delete form uses POST with CSRF - it's a normal form so submit works.
});

// FORM SUBMISSION VALIDATION (create/edit)
form.addEventListener("submit", function (e) {
    const pass = document.getElementById("password").value;
    const conf = document.getElementById("confirm_password").value;

    if (pass !== conf) {
        e.preventDefault();
        alert("Passwords do not match.");
        return false;
    }
});
