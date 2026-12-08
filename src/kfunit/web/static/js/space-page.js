document.addEventListener("DOMContentLoaded", () => {
    const slider = document.querySelector(".vertical-slider");
    const sliderValue = document.getElementById("sliderValue");
    if (slider && sliderValue) {
        slider.addEventListener("input", () => {
            sliderValue.textContent = slider.value;
        });
    }
});
