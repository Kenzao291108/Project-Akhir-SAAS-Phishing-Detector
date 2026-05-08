# Project Structure

```
src/
├── components/          # UI components, each in own folder with co-located CSS Module
│   ├── Navbar/
│   ├── HeroSection/
│   ├── FeatureSection/
│   ├── URLInput/
│   ├── LoadingIndicator/
│   ├── ResultDisplay/
│   └── ErrorDisplay/
├── hooks/
│   └── usePhishingDetector.ts   # Central state management hook
├── utils/
│   ├── validateURL.ts           # URL validation logic
│   └── apiClient.ts             # ML_API HTTP client
├── types.ts                     # Shared TypeScript interfaces & types
├── App.tsx                      # Root component, wires all components
├── index.css                    # Global styles & CSS custom properties
└── main.tsx                     # Entry point

tests/
├── validateURL.test.ts
├── apiClient.test.ts
├── usePhishingDetector.test.ts
└── properties/                  # Property-based tests (fast-check)
    └── property{N}.test.ts
```

## Conventions
- Each component folder contains `ComponentName.tsx` + `ComponentName.module.css`
- State management lives in `usePhishingDetector` hook — components receive state/handlers as props
- All errors displayed inline (no alert/popup)
- Validation runs client-side before any API call
- Responsive layout: 320px – 1920px; touch targets ≥ 44×44px on mobile
