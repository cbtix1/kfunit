// Simple client-side i18n for English/Korean.
// 
// 1.
// add "data-i18n" attributes to HTML elements that need translation.
// e.g. <h1 data-i18n="title">KFUnit Control</h1>
// 
// 2.
// add translations to the "translations" object for each supported language.
// e.g. en: {"title": "KFUnit Control"}
//
// 3.
// call applyLang() with the desired language to apply translations.
// e.g. applyLang("en")

const translations = {
    en: {
        "nav.home": "Home",
        "nav.space": "Space Control",
        "nav.recipe": "Recipe",
        "nav.settings": "Settings",
        "title": "KFUnit Control",
        "start-button": "Start",
        "device.counter": "Counter",
        "recipe.library": "Recipe List",
        "recipe.name": "Recipe name",
        "recipe.name-placeholder": "Enter a recipe name",
        "recipe.save": "Save",
        "recipe.blocks": "Action Blocks",
        "recipe.sequence": "Cooking Sequence",
        "recipe.sequence-empty": "Select an action block to add it to the cooking sequence.",
        "recipe.lower": "Lower basket",
        "recipe.shake-vertical": "Shake vertically",
        "recipe.shake-horizontal": "Shake horizontally",
        "recipe.raise": "Raise basket",
        "recipe.tilt": "Tilt",
        "recipe.cook": "Cook",
    },
    ko: {
        "nav.home": "홈",
        "nav.space": "공간 제어",
        "nav.recipe": "레시피",
        "nav.settings": "설정",
        "title": "KFUnit 제어",
        "start-button": "시작",
        "device.counter": "조리대",
        "recipe.library": "레시피 목록",
        "recipe.name": "레시피 이름",
        "recipe.name-placeholder": "레시피명을 입력하세요.",
        "recipe.save": "등록",
        "recipe.blocks": "동작블록",
        "recipe.sequence": "조리순서",
        "recipe.sequence-empty": "왼쪽에서 블록을 선택하여 조리 순서를 만드세요.",
        "recipe.lower": "바스켓 내리기",
        "recipe.shake-vertical": "상하흔들기",
        "recipe.shake-horizontal": "좌우흔들기",
        "recipe.raise": "바스켓 올리기",
        "recipe.tilt": "기름털기",
        "recipe.cook": "조리",
    },
};

const STORAGE_KEY = "kfunit.lang";
const SUPPORTED_LANGS = Object.keys(translations);

function detectDefaultLang() {
    const stored = localStorage.getItem(STORAGE_KEY);
    if (stored && SUPPORTED_LANGS.includes(stored)) {
        return stored;
    }
    const browserLang = (navigator.language || "en").slice(0, 2);
    return SUPPORTED_LANGS.includes(browserLang) ? browserLang : "en";
}

function applyLang(lang) {
    const dict = translations[lang] || translations.en;
    document.documentElement.lang = lang;
    document.querySelectorAll("[data-i18n]").forEach((el) => {
        const key = el.getAttribute("data-i18n");
        if (dict[key]) {
            el.textContent = dict[key];
        }
    });
    document.querySelectorAll("[data-i18n-placeholder]").forEach((el) => {
        const key = el.getAttribute("data-i18n-placeholder");
        if (dict[key]) {
            el.placeholder = dict[key];
        }
    });
    const select = document.getElementById("lang-select");
    if (select) {
        select.value = lang;
    }
    localStorage.setItem(STORAGE_KEY, lang);
    document.dispatchEvent(new CustomEvent("kfunit:languagechange", { detail: { lang } }));
}

function translate(key, lang = document.documentElement.lang) {
    const dict = translations[lang] || translations.en;
    return dict[key] || key;
}

document.addEventListener("DOMContentLoaded", () => {
    const lang = detectDefaultLang();
    applyLang(lang);
    const select = document.getElementById("lang-select");
    if (select) {
        select.addEventListener("change", (event) => {
            const selectedLang = event.target.value;
            if (SUPPORTED_LANGS.includes(selectedLang)) {
                applyLang(selectedLang);
            }
        });
    }
});
