const analysisForm = document.querySelector("#analysis-form");

if (analysisForm) {
    analysisForm.addEventListener("submit", () => {
        if (!analysisForm.checkValidity()) {
            return;
        }

        document.body.classList.add("is-analyzing");
        document.querySelector(".analysis-overlay")?.setAttribute("aria-hidden", "false");
    });
}

const tabButtons = document.querySelectorAll("[data-result-tab]");
const tabSections = document.querySelectorAll("[data-tab-section]");

tabButtons.forEach((button) => {
    button.addEventListener("click", () => {
        const target = button.dataset.resultTab;

        tabButtons.forEach((item) => item.classList.remove("is-active"));
        tabSections.forEach((section) => {
            section.classList.toggle("is-active", section.dataset.tabSection === target);
        });

        button.classList.add("is-active");
    });
});
