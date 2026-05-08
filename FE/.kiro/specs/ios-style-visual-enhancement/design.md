# Design Document

## iOS-Style Visual Enhancement

---

## Overview

iOS-Style Visual Enhancement adalah fitur peningkatan visual untuk aplikasi Phishing Detector yang menerapkan desain modern bergaya iOS dengan efek glassmorphism (frosted glass), gradient blending yang lebih smooth, dan elemen dekoratif background yang subtle. Fitur ini bersifat **pure CSS enhancement** — tidak mengubah struktur komponen React, state management, atau logika aplikasi yang sudah ada.

Pendekatan implementasi:
1. Menambahkan CSS properties baru ke file CSS Module yang sudah ada
2. Menggunakan CSS Custom Properties untuk nilai-nilai yang dapat dikonfigurasi (blur radius, opacity, colors)
3. Menerapkan progressive enhancement dengan fallback untuk browser yang tidak mendukung `backdrop-filter`
4. Mempertahankan responsive design yang sudah ada (320px - 1920px)

**Tidak ada perubahan pada:**
- Struktur komponen React (.tsx files)
- State management (usePhishingDetector hook)
- API client atau validation logic
- TypeScript interfaces

**Yang berubah:**
- File CSS Module untuk setiap komponen yang di-enhance
- `src/index.css` untuk menambahkan CSS custom properties baru
- `src/App.module.css` untuk background gradients dan decorative icons

---

## Architecture

Arsitektur aplikasi tetap sama — pure frontend SPA. Enhancement ini hanya menambahkan layer visual di atas struktur yang sudah ada.

```mermaid
graph TD
    A[Existing Components] -->|Enhanced with| B[Glassmorphism CSS]
    A -->|Enhanced with| C[Gradient Backgrounds]
    A -->|Enhanced with| D[Decorative Icons]
    
    B --> E[backdrop-filter: blur]
    B --> F[semi-transparent backgrounds]
    B --> G[subtle borders]
    
    C --> H[linear-gradient]
    C --> I[radial-gradient]
    
    D --> J[Absolute positioned SVG/Unicode icons]
    D --> K[Low opacity 0.05-0.15]
    D --> L[pointer-events: none]
```

**CSS Enhancement Strategy:**
- Glassmorphism: `backdrop-filter: blur()` + `background: rgba()` + `border`
- Fallback: `@supports not (backdrop-filter: blur())` dengan solid background
- Gradients: Multi-stop `linear-gradient()` untuk smooth color blending
- Decorative icons: Pseudo-elements (`::before`, `::after`) atau dedicated div dengan absolute positioning

---

## Components and Interfaces

### 1. Enhanced Navbar (Glassmorphism)

**File:** `src/components/Navbar/Navbar.module.css`

**Changes:**
- Background: `rgba(74, 189, 172, 0.8)` (semi-transparent Fresh color)
- Add: `backdrop-filter: blur(12px)`
- Add: `border-radius: 0 0 16px 16px` (rounded bottom corners)
- Add: `border-bottom: 1px solid rgba(255, 255, 255, 0.2)`
- Enhance: `box-shadow` dengan multiple layers untuk depth
- Fallback: `@supports not (backdrop-filter: blur())` → solid `#4ABDAC`

**Visual Effect:**
Navbar akan terlihat seperti frosted glass yang mengaburkan konten di belakangnya saat scroll, dengan rounded corners di bagian bawah.

---

### 2. Enhanced URL Input (Glassmorphism Card)

**File:** `src/components/URLInput/URLInput.module.css`

**Changes to `.container`:**
- Add wrapper class `.glassCard` untuk glassmorphism effect
- Background: `rgba(255, 255, 255, 0.7)`
- Add: `backdrop-filter: blur(10px)`
- Update: `border-radius: 20px` (lebih rounded)
- Add: `border: 1px solid rgba(255, 255, 255, 0.3)`
- Add: `box-shadow: 0 8px 32px rgba(0, 0, 0, 0.1), 0 2px 8px rgba(0, 0, 0, 0.05)` (multiple shadows)
- Add: `padding: 2rem` untuk breathing room

**Changes to `.input`:**
- Background: `rgba(255, 255, 255, 0.5)` (subtle transparency)
- Update: `border-radius: 12px`
- Add: `backdrop-filter: blur(5px)` (subtle blur)

---

### 3. Enhanced Result Display (Glassmorphism Card)

**File:** `src/components/ResultDisplay/ResultDisplay.module.css`

**Changes to `.card`:**
- Background: `rgba(255, 255, 255, 0.75)`
- Add: `backdrop-filter: blur(12px)`
- Update: `border-radius: 20px`
- Add: `border: 1px solid rgba(255, 255, 255, 0.3)`
- Update: `box-shadow: 0 8px 32px rgba(0, 0, 0, 0.12), 0 4px 16px rgba(0, 0, 0, 0.08)`

**Add new classes for inner glow:**
```css
.cardLegitimate {
  box-shadow: 
    inset 0 0 60px rgba(74, 189, 172, 0.1),
    0 8px 32px rgba(0, 0, 0, 0.12);
}

.cardPhishing {
  box-shadow: 
    inset 0 0 60px rgba(252, 74, 26, 0.1),
    0 8px 32px rgba(0, 0, 0, 0.12);
}
```

**Component change (minimal):**
Tambahkan conditional class di `ResultDisplay.tsx`:
```typescript
className={`${styles.card} ${result === 'Legitimate' ? styles.cardLegitimate : styles.cardPhishing}`}
```

---

### 4. Enhanced Feature Section Cards (Glassmorphism)

**File:** `src/components/FeatureSection/FeatureSection.module.css`

**Changes to `.card`:**
- Background: `rgba(255, 255, 255, 0.6)`
- Add: `backdrop-filter: blur(10px)`
- Update: `border-radius: 18px`
- Add: `border: 1px solid rgba(255, 255, 255, 0.25)`
- Update: `box-shadow` untuk hover state dengan intensitas lebih tinggi

**Hover enhancement:**
```css
.card:hover {
  backdrop-filter: blur(14px);
  box-shadow: 0 12px 40px rgba(0, 0, 0, 0.18);
  border-color: rgba(255, 255, 255, 0.4);
}
```

---

### 5. Enhanced Hero Section (Gradient Background)

**File:** `src/components/HeroSection/HeroSection.module.css`

**Changes to `.hero`:**
- Update background gradient untuk smooth blending:
```css
background: linear-gradient(
  135deg,
  #DFDCE3 0%,
  #F7B733 50%,
  #4ABDAC 100%
);
```
- Add: `position: relative` untuk decorative icons
- Add: `overflow: hidden` untuk clip decorative icons

**Add decorative icons via pseudo-elements:**
```css
.hero::before {
  content: '🛡️';
  position: absolute;
  font-size: 120px;
  opacity: 0.08;
  top: 20%;
  right: 10%;
  pointer-events: none;
  transform: rotate(-15deg);
}
```

---

### 6. App-Level Background Gradient & Decorative Icons

**File:** `src/App.module.css`

**Changes to `.app`:**
- Add background gradient overlay:
```css
.app {
  position: relative;
  background: linear-gradient(
    180deg,
    rgba(223, 220, 227, 0.3) 0%,
    rgba(74, 189, 172, 0.15) 50%,
    rgba(247, 183, 51, 0.2) 100%
  );
}
```

**Add decorative icons container:**
```css
.decorativeIcons {
  position: fixed;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  pointer-events: none;
  z-index: 0;
  overflow: hidden;
}

.iconShield {
  position: absolute;
  font-size: 180px;
  opacity: 0.06;
  color: var(--color-fresh);
  top: 15%;
  left: 5%;
  transform: rotate(-20deg);
}

.iconVirus {
  position: absolute;
  font-size: 140px;
  opacity: 0.08;
  color: var(--color-vermillion);
  bottom: 20%;
  right: 8%;
  transform: rotate(25deg);
}

.iconFraud {
  position: absolute;
  font-size: 160px;
  opacity: 0.07;
  color: var(--color-sunshine);
  top: 50%;
  right: 15%;
  transform: rotate(-10deg);
}

/* Hide on mobile to reduce clutter */
@media (max-width: 768px) {
  .iconShield,
  .iconFraud {
    display: none;
  }
  
  .iconVirus {
    font-size: 100px;
    opacity: 0.05;
  }
}
```

**Component change (minimal):**
Tambahkan decorative icons di `App.tsx`:
```typescript
<div className={styles.app}>
  <div className={styles.decorativeIcons}>
    <div className={styles.iconShield} aria-hidden="true">🛡️</div>
    <div className={styles.iconVirus} aria-hidden="true">🦠</div>
    <div className={styles.iconFraud} aria-hidden="true">⚠️</div>
  </div>
  {/* existing content */}
</div>
```

---

### 7. CSS Custom Properties Enhancement

**File:** `src/index.css`

**Add new custom properties:**
```css
:root {
  /* Existing colors */
  --color-fresh: #4ABDAC;
  --color-vermillion: #FC4A1A;
  --color-sunshine: #F7B733;
  --color-clean: #DFDCE3;
  
  /* Glassmorphism properties */
  --glass-blur: 12px;
  --glass-blur-light: 8px;
  --glass-blur-heavy: 16px;
  --glass-bg-white: rgba(255, 255, 255, 0.7);
  --glass-bg-white-light: rgba(255, 255, 255, 0.5);
  --glass-border: rgba(255, 255, 255, 0.3);
  
  /* Shadow properties */
  --shadow-glass: 0 8px 32px rgba(0, 0, 0, 0.1), 0 2px 8px rgba(0, 0, 0, 0.05);
  --shadow-glass-hover: 0 12px 40px rgba(0, 0, 0, 0.15), 0 4px 16px rgba(0, 0, 0, 0.08);
  
  /* Border radius */
  --radius-card: 20px;
  --radius-input: 12px;
  --radius-navbar: 16px;
}
```

---

## Data Models

Tidak ada perubahan pada data models. Semua TypeScript interfaces tetap sama:
- `URLCheckRequest`
- `URLCheckResponse`
- `AppState`
- `ValidationResult`

---

## Correctness Properties

**Property-Based Testing Assessment:**

This feature is **NOT suitable for property-based testing** because:

1. **Pure CSS styling** — no logic to test with varying inputs
2. **Visual rendering** — requires visual regression testing, not property tests
3. **No transformation functions** — no input/output behavior to verify
4. **Browser rendering behavior** — testing CSS effects requires browser-based tools

**Appropriate Testing Strategy:**

Instead of PBT, this feature should use:
- **Visual regression tests** (e.g., Percy, Chromatic, or manual QA)
- **Snapshot tests** for rendered HTML structure
- **Browser compatibility tests** for `backdrop-filter` support
- **Responsive design tests** across viewport sizes (320px - 1920px)
- **Accessibility tests** to ensure decorative elements don't interfere with screen readers

Therefore, the **Correctness Properties section is omitted** from this design document.

---

## Error Handling

Tidak ada error handling baru yang diperlukan karena ini adalah pure CSS enhancement. Namun, ada beberapa fallback scenarios:

| Scenario | Handling |
|---|---|
| Browser tidak support `backdrop-filter` | Fallback ke solid background dengan `@supports not (backdrop-filter: blur())` |
| Decorative icons tidak render (font issue) | Tidak critical — aplikasi tetap functional tanpa icons |
| Performance issue pada low-end device | Reduce blur radius via media query `@media (prefers-reduced-motion: reduce)` |
| High contrast mode | Decorative icons otomatis hidden, glassmorphism fallback ke solid |

**Fallback Example:**
```css
.navbar {
  background: rgba(74, 189, 172, 0.8);
  backdrop-filter: blur(12px);
}

@supports not (backdrop-filter: blur()) {
  .navbar {
    background: #4ABDAC; /* solid fallback */
  }
}
```

---

## Testing Strategy

### Visual Regression Tests

**Tool:** Manual QA atau Percy/Chromatic (jika tersedia)

**Test Cases:**
1. Navbar glassmorphism effect dengan konten di belakang
2. URL Input card dengan blur effect
3. Result Display dengan inner glow (Legitimate vs Phishing)
4. Feature cards hover state dengan enhanced shadow
5. Decorative icons positioning dan opacity
6. Gradient backgrounds smooth blending

**Viewports to test:**
- Mobile: 320px, 375px, 414px
- Tablet: 768px, 1024px
- Desktop: 1280px, 1920px

---

### Browser Compatibility Tests

**Browsers to test:**
- Chrome/Edge (latest) — full support
- Firefox (latest) — full support
- Safari (latest) — full support (Safari invented backdrop-filter)
- Chrome/Firefox (1 version old) — fallback testing

**Test `backdrop-filter` support:**
```javascript
const supportsBackdropFilter = CSS.supports('backdrop-filter', 'blur(10px)');
console.log('Backdrop filter supported:', supportsBackdropFilter);
```

---

### Accessibility Tests

**Manual checks:**
1. Decorative icons have `aria-hidden="true"`
2. Glassmorphism tidak mengurangi contrast ratio text (WCAG 4.5:1)
3. Focus indicators tetap visible pada glassmorphism backgrounds
4. Screen reader tidak membaca decorative icons
5. High contrast mode: glassmorphism fallback tidak break layout

**Automated tools:**
- axe DevTools untuk contrast checking
- Lighthouse accessibility audit

---

### Responsive Design Tests

**Test pada setiap breakpoint:**
- 320px: decorative icons reduced/hidden
- 768px: transition dari mobile ke desktop layout
- 1920px: decorative icons full size

**CSS media query tests:**
```css
@media (max-width: 768px) {
  /* Verify reduced decorative icons */
}

@media (prefers-reduced-motion: reduce) {
  /* Verify reduced blur effects */
}
```

---

### Performance Tests

**Metrics to monitor:**
- Paint time dengan glassmorphism vs tanpa
- Scroll performance (60fps target)
- Memory usage dengan decorative icons

**Tools:**
- Chrome DevTools Performance tab
- Lighthouse performance audit

**Acceptance criteria:**
- Scroll performance tetap ≥ 60fps
- First Contentful Paint increase < 100ms
- No layout shift dari decorative icons (CLS = 0)

---

### Unit Tests (Minimal)

Karena ini pure CSS, unit tests sangat minimal:

**Test 1: Decorative icons have correct aria-hidden**
```typescript
// tests/App.test.tsx
test('decorative icons are hidden from screen readers', () => {
  render(<App />);
  const icons = screen.queryAllByRole('img', { hidden: true });
  icons.forEach(icon => {
    expect(icon).toHaveAttribute('aria-hidden', 'true');
  });
});
```

**Test 2: Conditional class applied to ResultDisplay**
```typescript
// tests/ResultDisplay.test.tsx
test('applies cardLegitimate class when result is Legitimate', () => {
  const { container } = render(
    <ResultDisplay url="https://example.com" result="Legitimate" onReset={() => {}} />
  );
  const card = container.querySelector(`.${styles.card}`);
  expect(card).toHaveClass(styles.cardLegitimate);
});

test('applies cardPhishing class when result is Phishing', () => {
  const { container } = render(
    <ResultDisplay url="https://example.com" result="Phishing" onReset={() => {}} />
  );
  const card = container.querySelector(`.${styles.card}`);
  expect(card).toHaveClass(styles.cardPhishing);
});
```

---

## Implementation Notes

### CSS Organization

Setiap enhancement diorganisir dalam section yang jelas di file CSS Module:

```css
/* ===== Glassmorphism Enhancement ===== */
.navbar {
  /* glassmorphism properties */
}

/* ===== Fallback for unsupported browsers ===== */
@supports not (backdrop-filter: blur()) {
  /* fallback styles */
}

/* ===== Responsive adjustments ===== */
@media (max-width: 768px) {
  /* mobile styles */
}
```

### Progressive Enhancement Approach

1. **Base styles** (existing) — aplikasi tetap functional
2. **Glassmorphism layer** — enhanced visual untuk modern browsers
3. **Fallback layer** — solid backgrounds untuk older browsers
4. **Decorative layer** — optional icons yang tidak critical

### Performance Considerations

- `backdrop-filter` adalah GPU-accelerated di modern browsers
- Decorative icons menggunakan `transform` (GPU) bukan `top/left` animation
- `pointer-events: none` pada decorative elements untuk avoid hit-testing overhead
- Reduce decorative icons pada mobile untuk performance

### Accessibility Considerations

- Semua decorative elements: `aria-hidden="true"`
- Glassmorphism backgrounds: maintain WCAG contrast ratios
- Focus indicators: ensure visibility dengan `outline-offset`
- Reduced motion: respect `prefers-reduced-motion` media query

---

## Migration Path

Karena ini adalah enhancement, tidak ada breaking changes:

1. **Phase 1:** Update CSS custom properties di `src/index.css`
2. **Phase 2:** Enhance Navbar glassmorphism
3. **Phase 3:** Enhance card components (URLInput, ResultDisplay, FeatureSection)
4. **Phase 4:** Add background gradients dan decorative icons
5. **Phase 5:** Test across browsers dan viewports
6. **Phase 6:** Fine-tune blur radius, opacity, dan positioning

Setiap phase dapat di-deploy independently tanpa break existing functionality.
