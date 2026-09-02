# Design Specification

## Visual Reference

Primary reference: https://newsio.framer.website/

**Goal**: Recreate the visual principles and level of polish, not copy source code or branding.

## Design Principles

### 1. Editorial, Not Corporate
The site should feel like a premium editorial publication, not a government portal or SaaS dashboard.

### 2. Information-First
Design serves the content. Every visual element should make information easier to consume.

### 3. Effortless Scrolling
Users should naturally want to continue scrolling. Animation and rhythm guide the eye.

### 4. Trustworthy
Professional, clean, and verifiable. Never flashy or gimmicky.

## Visual Language

### Typography

| Element | Desktop | Mobile |
|---------|---------|--------|
| Display | 48-72px / 1.1 | 32-40px / 1.1 |
| H1 | 36-48px / 1.2 | 28-36px / 1.2 |
| H2 | 28-36px / 1.25 | 22-28px / 1.25 |
| H3 | 20-24px / 1.3 | 18-22px / 1.3 |
| Body | 16-18px / 1.6 | 15-16px / 1.6 |
| Small | 13-14px / 1.5 | 12-13px / 1.5 |
| Caption | 11-12px / 1.4 | 11px / 1.4 |

Font stack: `Inter, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif`

### Color System

```css
:root {
  /* Base */
  --color-primary: #1a1a2e;
  --color-background: #fafaf9;
  --color-surface: #ffffff;
  --color-surface-elevated: #ffffff;

  /* Text */
  --color-text: #1a1a2e;
  --color-text-secondary: #525252;
  --color-text-muted: #a3a3a3;

  /* Borders */
  --color-border: #e5e5e5;
  --color-border-light: #f0f0f0;

  /* Status */
  --color-success: #16a34a;
  --color-success-bg: #f0fdf4;
  --color-warning: #d97706;
  --color-warning-bg: #fffbeb;
  --color-danger: #dc2626;
  --color-danger-bg: #fef2f2;
  --color-info: #2563eb;
  --color-info-bg: #eff6ff;

  /* Category Colors */
  --color-exams: #7c3aed;
  --color-schemes: #0891b2;
  --color-business: #c2410c;

  /* Spacing */
  --space-xs: 4px;
  --space-sm: 8px;
  --space-md: 16px;
  --space-lg: 24px;
  --space-xl: 32px;
  --space-2xl: 48px;
  --space-3xl: 64px;
  --space-4xl: 96px;

  /* Border Radius */
  --radius-sm: 4px;
  --radius-md: 8px;
  --radius-lg: 12px;
  --radius-xl: 16px;
  --radius-full: 9999px;

  /* Shadows */
  --shadow-sm: 0 1px 2px rgba(0,0,0,0.05);
  --shadow-md: 0 4px 6px -1px rgba(0,0,0,0.1);
  --shadow-lg: 0 10px 15px -3px rgba(0,0,0,0.1);
  --shadow-xl: 0 20px 25px -5px rgba(0,0,0,0.1);

  /* Transitions */
  --transition-fast: 150ms ease;
  --transition-base: 250ms ease;
  --transition-slow: 400ms ease;
}
```

### Layout

- Max content width: 1200px
- Content max readable width: 720px (long-form text)
- Standard page padding: 24px mobile, 48px desktop
- Section spacing: 64-96px
- Grid: 12-column on desktop, stacked on mobile

### Card Design

Opportunity cards:
- Clean white background
- Subtle border or shadow
- Category color accent (left border or top bar)
- Clear title hierarchy
- Eligibility badge prominently placed
- Official source links clearly distinguished

## Animation System

### Scroll Reveal
- Elements fade in and translate up on scroll
- Staggered entrance for card groups
- Use `IntersectionObserver` for performance

### Transitions
- Page section transitions: fade + slight translate
- Card hover: subtle shadow lift
- Button hover: background shift + scale(1.02)
- Badge entrance: scale from 0.8 + fade in

### Reduced Motion
```css
@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after {
    animation-duration: 0.01ms !important;
    transition-duration: 0.01ms !important;
  }
}
```

## Mobile-First Breakpoints

```css
/* Mobile first */
/* sm: 640px - Large phones */
/* md: 768px - Tablets */
/* lg: 1024px - Desktop */
/* xl: 1280px - Large desktop */
```

### Mobile Requirements
- No horizontal overflow ever
- Tap targets minimum 44x44px
- Font size minimum 14px
- Comfortable spacing between interactive elements
- Bottom navigation (Explore, Saved, Profile, Home)
- Full-width cards
- Collapsible filters

## Component Patterns

### Navigation
- Sticky top nav on desktop
- Bottom tab bar on mobile
- Logo + category links on desktop
- Hamburger menu on tablet

### Buttons
```
Primary:    Filled, dark background, white text
Secondary:  Outlined, dark border
Ghost:      Text only, underline on hover
Category:   Filled with category color
```

### Forms
- Stepped wizard for onboarding (progress indicator at top)
- Clean input fields with labels
- Inline validation
- Mobile-friendly select dropdowns

### Badges / Status
```
Green:  ● Likely eligible
Amber:  ● Requires verification
Red:    ● Not eligible
Blue:   ● May become eligible
```

Always pair color with text label for accessibility.

## Image Treatment
- No stock photos for MVP
- Use category icons/illustrations
- SVG-based icons
- Clean, minimal imagery
- Lazy loading for all images

## Page-Specific Design Notes

### Homepage
- Editorial hero with large headline
- Category cards with distinct colors
- Featured opportunities section
- How-it-works section (3 steps)
- Trust section
- CTA section before footer

### Explore Page
- Filter sidebar (desktop) / filter drawer (mobile)
- Card grid (3 cols desktop, 1 col mobile)
- Sort dropdown
- Result count

### Opportunity Detail
- Full-width hero
- Structured content sections
- Eligibility explanation prominent
- Official sources clearly marked
- Related opportunities at bottom

### Onboarding (Phase 3 — Implemented)
- Full-screen steps with progress bar at top
- One question per screen for focus
- Option cards with icons for category selection
- Conditional steps (business profile only shown if business interest selected)
- Review step before submission showing all entered data
- Edit button on review page to jump back to specific steps
- Smooth step transitions with reduced-motion support
- Bottom action bar with Continue/Back buttons
- Safe area inset support for modern devices

### Results Page (Phase 3 — Implemented)
- Header with demo badge (clearly labeled as demo data)
- Stats bar showing count of matches per category
- Filter tabs (All, Exams, Schemes, Business)
- Result cards with:
  - Category color accent bar
  - Category badge + demo badge
  - Eligibility status indicator (likely match, verify, may become eligible)
  - Title, description, organization
  - "Why you're seeing this" explanation section with match icons
  - Footer with organization info and disabled "View details" button
- Staggered entrance animation for cards
- Sticky filter bar for easy access

### Dashboard (Phase 8+)
- Stats overview (cards per category)
- Best matches section
- Upcoming deadlines
- Saved opportunities
- Profile completion status

---

## Implementation Details (Phase 1)

### Files Created

| File | Purpose |
|------|---------|
| `css/tokens.css` | All CSS custom properties (colors, typography, spacing, shadows, etc.) |
| `css/base.css` | CSS reset, box-sizing, focus states, selection, sr-only |
| `css/typography.css` | Display, H1-H5, body, meta, editorial, quote classes |
| `css/layout.css` | Container, section, grid, flex, split, prose, stack, divider |
| `css/animations.css` | Scroll reveals, stagger, image reveal, reduced motion |
| `css/responsive.css` | Breakpoint overrides, visibility helpers, touch-friendly |
| `css/utilities.css` | Text, display, margin, padding, overflow, position helpers |
| `css/components/buttons.css` | Primary, accent, secondary, ghost, danger, sizes, states |
| `css/components/cards.css` | Base card, opportunity card, category card, date card, stat card |
| `css/components/badges.css` | Category, status, eligibility (4 states), tags, date badges |
| `css/components/forms.css` | Input, select, radio, checkbox, search, textarea, error states |
| `css/components/navigation.css` | Navbar, mobile menu, bottom nav, hamburger animation |
| `css/components/footer.css` | 4-column footer, brand, links, disclaimer |
| `css/components/misc.css` | Source card, ad slots, toast, modal, skeleton, empty, error, pagination, breadcrumb, progress, tabs |
| `js/core/scroll-reveal.js` | IntersectionObserver-based animations, reduced-motion aware |
| `js/core/navbar.js` | Sticky nav, scroll shadow, mobile menu toggle |
| `js/core/toast.js` | Toast notification system |
| `pages/design-system.html` | Complete visual QA showcase page |

### Typography System

**Fonts used:**
- `Libre Baskerville` — Editorial display, pull quotes, blockquotes (serif)
- `Oswald` — Heading hierarchy H1-H3, condensed display (sans-serif)
- `Inter` — Body text, UI elements, buttons, labels (sans-serif)

**Font loading:** Google Fonts with `display=swap` for performance.

**Hierarchy (10 levels):**
1. `.text-display` — Libre Baskerville, 60px/72px mobile 36px
2. `.text-h1` — Oswald, 48px, uppercase
3. `.text-h2` — Oswald, 36px, uppercase
4. `.text-h3` — Oswald, 24px, uppercase
5. `.text-h4` — Inter, 20px, semibold
6. `.text-h5` — Inter, 18px, medium
7. `.text-body-lg` — Inter, 18px
8. `.text-body` — Inter, 16px
9. `.text-body-sm` — Inter, 13px
10. `.text-meta` — Inter, 12px, uppercase, wide tracking

### Color System

**Brand:** Primary #0f172a (dark navy), Accent #c2410c (burnt orange)
**Background:** #fafaf9 (warm white)
**Eligibility states:** Green/Amber/Red/Blue with matching backgrounds and borders
**Categories:** Exams #7c3aed, Schemes #0891b2, Business #c2410c

### Animation System

**Implementation:** IntersectionObserver-based, not scroll listeners.
**Classes:** `.reveal`, `.reveal-fade`, `.reveal-left`, `.reveal-right`, `.reveal-scale`, `.stagger`
**Reduced motion:** All animations disabled when `prefers-reduced-motion: reduce` is active.

### Responsive Breakpoints

- Mobile first: base styles are mobile
- 768px: Tablet (2-column grids, desktop nav)
- 1024px: Desktop (3-column grids, full nav)
- 1280px: Large desktop (4-column grids)

### Accessibility Decisions

- Semantic HTML throughout (nav, main, section, footer, button)
- `aria-label` on navigation landmarks
- `aria-expanded` on mobile toggle
- `role="menu"` on mobile menu
- Visible focus states (2px accent outline)
- Screen-reader-only text class `.sr-only`
- Minimum 44px touch targets on all interactive elements
- Color never used as sole indicator (always paired with text)
- `prefers-reduced-motion` fully supported
