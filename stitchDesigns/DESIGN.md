---
name: MuleShield Sentinel
colors:
  surface: '#0f131d'
  surface-dim: '#0f131d'
  surface-bright: '#353944'
  surface-container-lowest: '#0a0e18'
  surface-container-low: '#171b26'
  surface-container: '#1c1f2a'
  surface-container-high: '#262a35'
  surface-container-highest: '#313540'
  on-surface: '#dfe2f1'
  on-surface-variant: '#c2c6d6'
  inverse-surface: '#dfe2f1'
  inverse-on-surface: '#2c303b'
  outline: '#8c909f'
  outline-variant: '#424754'
  surface-tint: '#adc6ff'
  primary: '#adc6ff'
  on-primary: '#002e6a'
  primary-container: '#4d8eff'
  on-primary-container: '#00285d'
  inverse-primary: '#005ac2'
  secondary: '#b9c8de'
  on-secondary: '#233143'
  secondary-container: '#39485a'
  on-secondary-container: '#a7b6cc'
  tertiary: '#ffb786'
  on-tertiary: '#502400'
  tertiary-container: '#df7412'
  on-tertiary-container: '#461f00'
  error: '#ffb4ab'
  on-error: '#690005'
  error-container: '#93000a'
  on-error-container: '#ffdad6'
  primary-fixed: '#d8e2ff'
  primary-fixed-dim: '#adc6ff'
  on-primary-fixed: '#001a42'
  on-primary-fixed-variant: '#004395'
  secondary-fixed: '#d4e4fa'
  secondary-fixed-dim: '#b9c8de'
  on-secondary-fixed: '#0d1c2d'
  on-secondary-fixed-variant: '#39485a'
  tertiary-fixed: '#ffdcc6'
  tertiary-fixed-dim: '#ffb786'
  on-tertiary-fixed: '#311400'
  on-tertiary-fixed-variant: '#723600'
  background: '#0f131d'
  on-background: '#dfe2f1'
  surface-variant: '#313540'
  surface-card: '#161B26'
  risk-low: '#10B981'
  risk-medium: '#F59E0B'
  risk-high: '#F97316'
  risk-critical: '#EF4444'
  data-orange: '#F7931A'
  background-deep: '#030304'
typography:
  display-kpi:
    fontFamily: Space Grotesk
    fontSize: 40px
    fontWeight: '700'
    lineHeight: 48px
    letterSpacing: -0.02em
  headline-lg:
    fontFamily: Space Grotesk
    fontSize: 32px
    fontWeight: '600'
    lineHeight: 40px
  headline-md:
    fontFamily: Space Grotesk
    fontSize: 24px
    fontWeight: '600'
    lineHeight: 32px
  body-lg:
    fontFamily: Inter
    fontSize: 18px
    fontWeight: '400'
    lineHeight: 28px
  body-md:
    fontFamily: Inter
    fontSize: 14px
    fontWeight: '400'
    lineHeight: 20px
  label-caps:
    fontFamily: JetBrains Mono
    fontSize: 12px
    fontWeight: '500'
    lineHeight: 16px
    letterSpacing: 0.05em
  table-data:
    fontFamily: Inter
    fontSize: 13px
    fontWeight: '500'
    lineHeight: 18px
  headline-lg-mobile:
    fontFamily: Space Grotesk
    fontSize: 28px
    fontWeight: '600'
    lineHeight: 36px
rounded:
  sm: 0.25rem
  DEFAULT: 0.5rem
  md: 0.75rem
  lg: 1rem
  xl: 1.5rem
  full: 9999px
spacing:
  unit: 4px
  gutter: 24px
  margin-page: 40px
  container-padding: 20px
  stack-sm: 8px
  stack-md: 16px
  stack-lg: 32px
---

## Brand & Style

This design system is engineered for high-stakes fraud investigation and enterprise security. The brand personality is clinical, authoritative, and vigilant. It prioritizes rapid information processing and cognitive clarity over decorative flair.

The design style is **Corporate Modern with a "Glass-Dark" influence**. It utilizes a deep, multi-layered dark mode palette to reduce eye strain during long investigation sessions. The aesthetic is defined by high-contrast data visualization against a charcoal canvas, utilizing precision geometry and intentional whitespace to maintain a sense of calm under operational pressure. There are no playful elements; every visual choice serves a functional purpose in the threat-detection workflow.

## Colors

The color architecture is built on a **Deep Neutral Base** (#0B0F19) to provide maximum contrast for critical alerts. 

- **Primary Action**: Vibrant Blue (#3B82F6) is reserved strictly for primary calls to action and active navigation states.
- **Surface Strategy**: Use the "Surface-Card" (#161B26) for containers to create a subtle hierarchy against the "Background-Deep" (#030304).
- **Semantic Severity**: The 4-step risk scale is the most prominent chromatic element. These colors should be used for status pills, trend lines, and urgency indicators. Use them sparingly to avoid "dashboard fatigue," ensuring that Critical Red (#EF4444) immediately draws the investigator's eye.

## Typography

The typographic system utilizes a tri-font approach to maximize legibility in complex data environments:

1.  **Space Grotesk (Headlines/KPIs)**: Used for primary headings and large numerical metrics. Its geometric structure feels technical and modern.
2.  **Inter (Body/Interface)**: The workhorse for all UI controls, descriptions, and list items. It provides exceptional readability at small sizes.
3.  **JetBrains Mono (Labels/Data)**: Used for metadata, timestamps, transaction IDs, and table headers. The monospaced nature ensures that columns of numbers align perfectly for quick scanning.

**Hierarchy Note:** Use `label-caps` for all uppercase metadata labels to differentiate them from actionable body text.

## Layout & Spacing

The system follows a **12-column Fixed Grid** for desktop dashboards, transitioning to a fluid single-column stack for mobile. 

- **Density**: Despite being a data-heavy application, the layout maintains "Generous Breathing Room." Use `stack-lg` (32px) between major dashboard widgets to prevent visual clutter.
- **Sidebar**: A fixed left-hand navigation rail (width: 240px) provides consistent access to investigation queues.
- **Data Tables**: Use a condensed vertical rhythm within tables (12px padding) but maintain wide gutters (24px) between columns to ensure clear horizontal scanning across transaction rows.

## Elevation & Depth

This design system avoids traditional heavy shadows in favor of **Tonal Layering and Precision Outlines**.

- **Level 0 (Background)**: `#030304` - The canvas.
- **Level 1 (Cards/Widgets)**: `#161B26` - Subtle elevation, used for the primary dashboard containers.
- **Level 2 (Modals/Popovers)**: `#1F2937` - Lightest surface, used for elements that sit on top of the UI.
- **Borders**: Instead of shadows, use a 1px solid border (`#ffffff10`) on all cards to define edges. 
- **Active State**: Use a subtle `primary_color` (Blue) outer glow (4px blur, 0.2 opacity) to indicate focused input fields or selected investigation files.

## Shapes

The shape language is disciplined and professional. 
- **Containers**: Standard cards and dashboard widgets use a **10px radius** (`rounded-lg` equivalent).
- **Buttons/Inputs**: Use a **6px radius** to maintain a sharper, more precise appearance than the containers they inhabit.
- **Pills**: Risk status indicators (Low/Medium/High) use a fully rounded "pill" shape to distinguish them from interactive buttons.

## Components

- **Primary Buttons**: Solid Vibrant Blue (#3B82F6) with white text. High-contrast, sharp corners (6px).
- **Risk Pills**: Background color at 15% opacity of the semantic color (e.g., Critical Red), with 100% opacity text of the same color. 
- **Data Tables**: Row-based hover states using `#1F2937`. No vertical grid lines; use subtle horizontal dividers (`#ffffff05`).
- **Input Fields**: Dark backgrounds (`#030304`), 1px border (`#374151`), and `label-caps` for field headers.
- **KPI Cards**: Feature a `display-kpi` number, a `label-caps` title, and a small sparkline showing the 24-hour trend of that specific metric.
- **Search Bar**: A prominent, full-width global search component at the top of the dashboard, using a glassmorphic background blur (10px) when scrolling.