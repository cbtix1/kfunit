let currentDevices = [];

document.addEventListener("DOMContentLoaded", () =>{
    // Delegated so the click still works after htmx swaps #cook-page-status.
    document.addEventListener("click", async (event) => {
        if (!event.target.closest(".kfw-recipe-card")) {
            return;
        }
        try {
            await fetch("/api/ctx/set", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json",
                },
                body: JSON.stringify({ path: "act_request", value: "recipe" }),
            });
        } catch (error) {
            console.error("Failed to set act request:", error);
        }
    });
    const modal = document.querySelector(".modal");
    const modalCloseButton = document.querySelector(".modal-close-button");
    // Delegated so the click still works after htmx swaps #recipe-view.
    document.addEventListener("click", (event) => {
        if (event.target.closest(".modal-open-button")) {
            modal?.showModal();
        }
    });
    if (modalCloseButton) {
        modalCloseButton.addEventListener("click", () => {
            modal?.close();
        });
    }
    document.body.addEventListener("htmx:afterRequest", (event) => {
        if (event.target.closest(".recipe-list-item") && event.detail.successful) {
            modal?.close();
        }
    });
});