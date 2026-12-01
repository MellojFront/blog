function applyWrap(textarea, openTag, closeTag) {
    const start = textarea.selectionStart;
    const end = textarea.selectionEnd;
    const selected = textarea.value.substring(start, end) || "текст";
    textarea.setRangeText(
        openTag + selected + closeTag,
        start,
        end,
        "select",
    );
    textarea.setSelectionRange(
        start + openTag.length,
        start + openTag.length + selected.length,
    );
    textarea.focus();
}

function mdAction(btn, openTag, closeTag) {
    const editor = btn.closest(".obsidian-editor");
    const textarea = editor.querySelector("textarea");
    if (textarea.style.display === "none") {
        toggleObsidianPreview(editor.querySelector(".preview-toggle"));
    }
    applyWrap(textarea, openTag, closeTag);
}

function mdHotkeys(e, textarea) {
    if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "b") {
        e.preventDefault();
        applyWrap(textarea, "**", "**");
    } else if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "i") {
        e.preventDefault();
        applyWrap(textarea, "*", "*");
    }
}

async function toggleObsidianPreview(btn) {
    const editor = btn.closest(".obsidian-editor");
    const textarea = editor.querySelector("textarea");
    const preview = editor.querySelector(".editor-preview");
    const isPreview = preview.style.display === "block";

    if (isPreview) {
        preview.style.display = "none";
        textarea.style.display = "block";
        btn.classList.remove("active-preview");
        textarea.focus();
    } else {
        const formData = new FormData();
        formData.append("content", textarea.value || "*Пусто...*");
        const res = await fetch("/api/preview", {
            method: "POST",
            body: formData,
        });
        preview.innerHTML = await res.text();

        textarea.style.display = "none";
        preview.style.display = "block";
        btn.classList.add("active-preview");
    }
}
