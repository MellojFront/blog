const TAG_PALETTE = [
    ["#16a34a", "#ffffff"],
    ["#2563eb", "#ffffff"],
    ["#9333ea", "#ffffff"],
    ["#d97706", "#ffffff"],
    ["#db2777", "#ffffff"],
    ["#0d9488", "#ffffff"],
];

function getTagStyle(name) {
    let sum = 0;
    for (let i = 0; i < name.length; i++) sum += name.charCodeAt(i);
    const [bg, fg] = TAG_PALETTE[sum % TAG_PALETTE.length];
    return `background-color: ${bg}; color: ${fg};`;
}

function renderTagPills(wrapper) {
    const hidden = wrapper.querySelector('input[type="hidden"]');
    const container = wrapper.querySelector(".tags-pills-container");
    const tags = hidden.value
        .split(",")
        .map((t) => t.trim())
        .filter(Boolean);

    container.innerHTML = "";
    tags.forEach((tag) => {
        const pill = document.createElement("span");
        pill.className = "tag-pill";
        pill.style.cssText = getTagStyle(tag);
        pill.innerHTML = `${tag} <span class="tag-remove-btn" onclick="removeTag(this, '${tag}')">×</span>`;
        container.appendChild(pill);
    });
}

function addTagFromInput(input) {
    const raw = input.value.replace(/,/g, "").trim().toLowerCase();
    if (!raw) return;

    const wrapper = input.closest(".tags-input-wrapper");
    const hidden = wrapper.querySelector('input[type="hidden"]');
    const tags = hidden.value
        .split(",")
        .map((t) => t.trim())
        .filter(Boolean);

    if (!tags.includes(raw)) {
        tags.push(raw);
        hidden.value = tags.join(",");
        renderTagPills(wrapper);
    }
    input.value = "";
}

function selectSuggestedTag(btn, tagName) {
    const wrapper = btn.closest(".tag-suggestions").previousElementSibling;
    const hidden = wrapper.querySelector('input[type="hidden"]');
    const tags = hidden.value
        .split(",")
        .map((t) => t.trim())
        .filter(Boolean);

    if (!tags.includes(tagName)) {
        tags.push(tagName);
        hidden.value = tags.join(",");
        renderTagPills(wrapper);
    }
}

function removeTag(btn, tagToRemove) {
    const wrapper = btn.closest(".tags-input-wrapper");
    const hidden = wrapper.querySelector('input[type="hidden"]');
    const tags = hidden.value
        .split(",")
        .map((t) => t.trim())
        .filter((t) => t && t !== tagToRemove);
    hidden.value = tags.join(",");
    renderTagPills(wrapper);
}

function handleTagKey(e, input) {
    if (e.key === "Enter" || e.key === ",") {
        e.preventDefault();
        addTagFromInput(input);
    } else if (e.key === "Backspace" && !input.value) {
        const wrapper = input.closest(".tags-input-wrapper");
        const hidden = wrapper.querySelector('input[type="hidden"]');
        const tags = hidden.value
            .split(",")
            .map((t) => t.trim())
            .filter(Boolean);
        tags.pop();
        hidden.value = tags.join(",");
        renderTagPills(wrapper);
    }
}

document.addEventListener("focusout", (e) => {
    if (e.target.matches('.tags-input-wrapper input[type="text"]')) {
        addTagFromInput(e.target);
    }
});

document.addEventListener("submit", (e) => {
    const tagInput = e.target.querySelector(
        '.tags-input-wrapper input[type="text"]',
    );
    if (tagInput) addTagFromInput(tagInput);
});

function initAllTagInputs() {
    document
        .querySelectorAll(".tags-input-wrapper")
        .forEach(renderTagPills);
}

if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", initAllTagInputs);
} else {
    initAllTagInputs();
}