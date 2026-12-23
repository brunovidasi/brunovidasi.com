// ==========================================================================
// Colour themes, picked from the Command Palette like VS Code's own.
//
// A theme is only a set of design tokens in style.css, switched by
// `data-theme` on <html>. The saved choice is applied by a small inline
// script in index.html, before the first paint; this module handles changes.
// ==========================================================================

/** Also read by the inline script in index.html. */
const STORAGE_KEY = 'bv-theme';
const DEFAULT_THEME = 'amber';
const LOGO_SRC = 'assets/bv-logo.svg';
/** The accent drawn into the logo file. */
const LOGO_ACCENT = '#ffb454';

export const THEMES = [
  { id: 'amber',  label: 'Amber',  meta: 'default' },
  { id: 'lime',   label: 'Lime',   meta: 'black & lime' },
  { id: 'bottle', label: 'Bottle', meta: 'deep green' }
];

const listeners = [];

/** Runs `fn` after every theme change, for anything that can't use CSS variables. */
export function onThemeChange(fn){ listeners.push(fn); }

export function themeToken(name){
  return getComputedStyle(document.documentElement).getPropertyValue(name).trim();
}

export function currentTheme(){
  const id = document.documentElement.dataset.theme;
  return THEMES.some(t => t.id === id) ? id : DEFAULT_THEME;
}

/** Shows a theme without saving it, which is what the picker does while browsing. */
export function previewTheme(id){
  if(id === currentTheme()) return;
  document.documentElement.dataset.theme = id;
  paintLogo();
  listeners.forEach(fn => fn());
}

export function setTheme(id){
  previewTheme(id);
  try { localStorage.setItem(STORAGE_KEY, id); } catch(e){ /* private mode: lasts for this visit */ }
}

let logoSvg = null;

/** The logo is an <img>, out of reach of CSS variables, so its accent is swapped in the source. */
async function paintLogo(){
  const logos = document.querySelectorAll('.titlebar-logo, .bg-overlay-logo');
  if(currentTheme() === DEFAULT_THEME){
    logos.forEach(img => { img.src = LOGO_SRC; });
    return;
  }
  try {
    logoSvg = logoSvg || await (await fetch(LOGO_SRC)).text();
  } catch(e){
    return;
  }
  // Read after the await: the theme may have moved on while the file loaded.
  if(currentTheme() === DEFAULT_THEME) return;
  const src = 'data:image/svg+xml,' + encodeURIComponent(logoSvg.replaceAll(LOGO_ACCENT, themeToken('--accent')));
  logos.forEach(img => { img.src = src; });
}

export function initTheme(){
  if(currentTheme() !== DEFAULT_THEME) paintLogo();
}
