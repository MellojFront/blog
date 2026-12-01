const htmlEl = document.documentElement;
const themeDropdown = document.getElementById("theme-dropdown");
const currentThemeIcon = document.getElementById("current-theme-icon");

const THEME_ICONS = {
  light: `<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="4"></circle><path d="M12 2v2M12 20v2M4.93 4.93l1.41 1.41M17.66 17.66l1.41 1.41M2 12h2M20 12h2M6.34 17.66l-1.41 1.41M19.07 4.93l-1.41 1.41"></path></svg>`,
  dark: `<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3a6 6 0 0 0 9 9 9 9 0 1 1-9-9Z"></path></svg>`,
  auto: `<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="2" y="3" width="20" height="14" rx="2" ry="2"></rect><line x1="8" y1="21" x2="16" y2="21"></line><line x1="12" y1="17" x2="12" y2="21"></line></svg>`
};

function applyTheme(theme) {
  if (theme === "auto" || !theme) {
    htmlEl.removeAttribute("data-theme");
    localStorage.removeItem("theme");
    if (currentThemeIcon) currentThemeIcon.innerHTML = THEME_ICONS.auto;
  } else {
    htmlEl.setAttribute("data-theme", theme);
    localStorage.setItem("theme", theme);
    if (currentThemeIcon) currentThemeIcon.innerHTML = THEME_ICONS[theme];
  }
}

applyTheme(localStorage.getItem("theme") || "auto");

if (themeDropdown) {
  themeDropdown.querySelectorAll("[data-theme-value]").forEach((link) => {
    link.addEventListener("click", (e) => {
      e.preventDefault();
      const selectedTheme = link.getAttribute("data-theme-value");
      applyTheme(selectedTheme);
      themeDropdown.removeAttribute("open");
    });
  });
}
