// ===============================
// LOADING OVERLAY HANDLER
// ===============================

document.addEventListener("DOMContentLoaded", function () {
    const loading = document.getElementById("loadingOverlay");

    const normalForm = document.getElementById("normalForm");
    const ultraForm = document.getElementById("ultraForm");

    // Normal Protect
    if (normalForm) {
        normalForm.addEventListener("submit", function () {
            loading.style.display = "flex";
        });
    }

    // ULTRA Protect
    if (ultraForm) {
        ultraForm.addEventListener("submit", function () {
            loading.style.display = "flex";
        });
    }
});
