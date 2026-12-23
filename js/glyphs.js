// ==========================================================================
// The living background: a grid of the boot rain's characters behind the
// editor. It is blank at rest. Cells light up around the pointer, a ripple
// runs out from the click that opened a file, and on intro.js the grid holds
// the <BV/> mark, which dissolves as the page scrolls.
//
// Only cells whose brightness changed are redrawn, and the frame loop stops
// as soon as nothing is moving. Desktop only: on a phone the editor is as tall
// as the whole page, and there is no pointer to react to.
// ==========================================================================

import { MOBILE_BREAKPOINT } from './config.js';
import { state } from './state.js';
import { onThemeChange, themeToken } from './theme.js';

const CHARS = '01{}<>/;=()bruno';
/** Wanted cell size, in CSS pixels. */
const CELL_W = 7;
const CELL_H = 10;
/** Brightness steps; a cell is only redrawn when it moves to another step. */
const LEVELS = 14;
const POINTER_RADIUS = 74;
const RIPPLE_MS = 750;
const RIPPLE_BAND = 46;
/** Editor width from which there is room for the mark beside the code block. */
const MARK_MIN_WIDTH = 900;
/** Scroll distance over which the mark dissolves. */
const MARK_FADE_PX = 260;

const calm = matchMedia('(prefers-reduced-motion: reduce)');
const mobile = matchMedia(MOBILE_BREAKPOINT);

let main, editor, canvas, ctx;
let markImage = null;
let atlas = null;
/** Real cell size: whole device pixels, and the same in CSS pixels. */
let tileW = 0, tileH = 0;
let cellW = CELL_W, cellH = CELL_H;
let cols = 0, rows = 0;
let width = 0, height = 0;
/** Per cell: fading brightness, step on screen, character, and 0 / 1 white / 2 accent for the mark. */
let energy, shown, chars, mark;
let markOn = 0;
let ripple = null;
let raf = 0;
const pointer = { x: 0, y: 0, moved: false };
const lastPress = { x: 0, y: 0 };

const randomChar = ()=> (Math.random() * CHARS.length) | 0;

/** The boot screen covers the page, so the mark waits for it to lift. */
function isBooting(){
  const boot = document.getElementById('boot');
  return !!boot && !boot.classList.contains('hide');
}

function markGoal(){
  if(state.activeId !== 'intro' || isBooting()) return 0;
  return Math.max(0, 1 - editor.scrollTop / MARK_FADE_PX);
}

// ---- Drawing --------------------------------------------------------------

/**
 * Every character in every colour, one tile per cell, in whole device pixels.
 * The font is a little taller than a cell; drawn straight onto the canvas its
 * edges would land in the neighbouring cells and be left behind when this one
 * is cleared. A tile holds exactly what clearing a cell removes.
 */
function buildAtlas(dpr){
  const colours = [themeToken('--muted'), themeToken('--title'), themeToken('--accent')];
  atlas = document.createElement('canvas');
  atlas.width = tileW * CHARS.length;
  atlas.height = tileH * colours.length;
  const a = atlas.getContext('2d');
  a.font = `700 ${9.5 * dpr}px "JetBrains Mono", monospace`;
  a.textAlign = 'center';
  a.textBaseline = 'middle';
  colours.forEach((colour, row)=>{
    a.fillStyle = colour;
    [...CHARS].forEach((char, col)=>{
      a.save();
      a.beginPath();
      a.rect(col * tileW, row * tileH, tileW, tileH);
      a.clip();
      a.fillText(char, (col + .5) * tileW, (row + .5) * tileH);
      a.restore();
    });
  });
}

/** Samples the logo onto the grid, level with the code block it sits beside. */
function buildMark(){
  mark.fill(0);
  const code = document.querySelector('#panel-intro code.block').getBoundingClientRect();
  if(width < MARK_MIN_WIDTH || !markImage.naturalWidth || !code.height) return;

  const markCols = Math.round(Math.min(width * .45, 640) / cellW);
  const markRows = Math.round(markCols * cellW * (markImage.naturalHeight / markImage.naturalWidth) / cellH);
  const left = cols - markCols - 7;
  const codeMiddle = code.top - main.getBoundingClientRect().top + editor.scrollTop + code.height / 2;
  const top = Math.round(codeMiddle / cellH - markRows / 2);

  // Three samples a cell each way, reading the middle one.
  const sample = document.createElement('canvas');
  sample.width = markCols * 3;
  sample.height = markRows * 3;
  const s = sample.getContext('2d');
  s.drawImage(markImage, 0, 0, sample.width, sample.height);
  const data = s.getImageData(0, 0, sample.width, sample.height).data;

  for(let r = 0; r < markRows; r++){
    if(r + top < 0 || r + top >= rows) continue;
    for(let c = 0; c < markCols; c++){
      const p = ((r * 3 + 1) * sample.width + c * 3 + 1) * 4;
      if(data[p + 3] < 110) continue;
      // The logo's accent parts carry far less blue than its white ones.
      mark[(r + top) * cols + c + left] = data[p + 2] < 150 ? 2 : 1;
    }
  }
}

function resize(){
  width = mobile.matches ? 0 : main.clientWidth;
  height = mobile.matches ? 0 : main.clientHeight;
  const dpr = Math.min(window.devicePixelRatio || 1, 2);
  tileW = Math.round(CELL_W * dpr);
  tileH = Math.round(CELL_H * dpr);
  cellW = tileW / dpr;
  cellH = tileH / dpr;
  canvas.width = Math.round(width * dpr);
  canvas.height = Math.round(height * dpr);
  cols = Math.ceil(canvas.width / tileW);
  rows = Math.ceil(canvas.height / tileH);
  const cells = cols * rows;
  if(!cells) return;
  energy = new Float32Array(cells);
  shown = new Int8Array(cells);
  chars = Uint8Array.from({ length: cells }, randomChar);
  mark = new Uint8Array(cells);
  buildAtlas(dpr);
  buildMark();
  wake();
}

// ---- Animation ------------------------------------------------------------

function wake(){
  if(!raf && cols) raf = requestAnimationFrame(frame);
}

function lightPointer(){
  pointer.moved = false;
  const { x, y } = pointer;
  const R = POINTER_RADIUS;
  const rowEnd = Math.min(rows - 1, Math.ceil((y + R) / cellH));
  const colEnd = Math.min(cols - 1, Math.ceil((x + R) / cellW));
  for(let r = Math.max(0, Math.floor((y - R) / cellH)); r <= rowEnd; r++){
    for(let c = Math.max(0, Math.floor((x - R) / cellW)); c <= colEnd; c++){
      const distance = Math.hypot((c + .5) * cellW - x, (r + .5) * cellH - y);
      if(distance > R) continue;
      const i = r * cols + c;
      energy[i] = Math.max(energy[i], (1 - distance / R) * .55);
      if(mark[i] && Math.random() < .12) flip(i);
    }
  }
}

/** Gives a cell another character, and marks it to be redrawn. */
function flip(i){
  chars[i] = randomChar();
  shown[i] = -1;
}

function frame(now){
  raf = 0;
  if(!cols) return;

  const goal = markGoal();
  markOn = calm.matches || Math.abs(goal - markOn) < .01 ? goal : markOn + (goal - markOn) * .09;
  let busy = markOn !== goal;

  if(pointer.moved) lightPointer();

  let radius = -1;
  if(ripple){
    const t = (now - ripple.start) / RIPPLE_MS;
    if(t < 1) radius = Math.max(0, t) * ripple.reach;
    else ripple = null;
    busy = true;
  }

  for(let r = 0, i = 0; r < rows; r++){
    for(let c = 0; c < cols; c++, i++){
      if(radius >= 0){
        const behind = radius - Math.hypot(c * cellW - ripple.x, r * cellH - ripple.y);
        if(behind > 0 && behind < RIPPLE_BAND && Math.random() < .3){
          energy[i] = Math.max(energy[i], .5 * (1 - radius / ripple.reach * .6));
          flip(i);
        }
      }
      let e = energy[i];
      if(e > 0){
        e = e < .03 ? 0 : e * .93;
        energy[i] = e;
        busy = true;
      }
      // Each of the mark's cells has its own threshold, so it assembles and
      // dissolves character by character instead of fading as one.
      const held = mark[i] && ((i * 7919) % 97) / 97 < markOn ? (mark[i] === 2 ? .85 : .72) : 0;
      const level = Math.round(Math.min(1, held + e * .5) * LEVELS);
      if(level === shown[i]) continue;
      shown[i] = level;
      const x = c * tileW, y = r * tileH;
      ctx.clearRect(x, y, tileW, tileH);
      if(!level) continue;
      ctx.globalAlpha = level / LEVELS;
      ctx.drawImage(atlas, chars[i] * tileW, (held ? mark[i] : 0) * tileH, tileW, tileH, x, y, tileW, tileH);
    }
  }

  if(busy) wake();
}

// ---- Called by the rest of the site ---------------------------------------

/** The boot screen has lifted. */
export function revealGlyphs(){
  if(cols) buildMark();
  wake();
}

/** Another file was opened: ripple out from the click that did it. */
export function rippleGlyphs(){
  if(!cols) return;
  if(state.activeId === 'intro') buildMark();
  if(!calm.matches){
    const box = main.getBoundingClientRect();
    ripple = {
      x: lastPress.x - box.left,
      y: lastPress.y - box.top,
      start: performance.now(),
      reach: Math.hypot(width, height) + RIPPLE_BAND
    };
  }
  wake();
}

export function initGlyphs(){
  main = document.querySelector('.main');
  editor = document.getElementById('editorArea');
  canvas = document.getElementById('glyphs');
  ctx = canvas.getContext('2d');

  main.addEventListener('pointermove', (e)=>{
    if(e.pointerType === 'touch' || calm.matches || !cols) return;
    const box = main.getBoundingClientRect();
    pointer.x = e.clientX - box.left;
    pointer.y = e.clientY - box.top;
    pointer.moved = true;
    wake();
  }, { passive: true });
  document.addEventListener('pointerdown', (e)=>{
    lastPress.x = e.clientX;
    lastPress.y = e.clientY;
  }, { capture: true, passive: true });
  editor.addEventListener('scroll', ()=>{
    if(state.activeId === 'intro') wake();
  }, { passive: true });

  // Idle life: a few of the mark's characters change while it is on screen.
  setInterval(()=>{
    if(document.hidden || calm.matches || !cols || markOn < .5) return;
    for(let n = 0; n < 130; n++){
      const i = (Math.random() * mark.length) | 0;
      if(mark[i]) flip(i);
    }
    wake();
  }, 140);

  markImage = new Image();
  markImage.onload = resize;
  markImage.src = 'assets/bv-logo.svg';
  new ResizeObserver(resize).observe(main);
  document.fonts.load('700 10px "JetBrains Mono"').then(resize, ()=>{});
  onThemeChange(resize);
}
