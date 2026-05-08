# Phishing Detector

Frontend SPA untuk memeriksa keamanan URL menggunakan Machine Learning API.

## Tech Stack

- React 18 + TypeScript
- Vite (build tool & dev server)
- CSS Modules untuk component styling
- Vitest untuk testing
- fast-check untuk property-based testing

## Color Palette

- Fresh/Primary: `#4ABDAC` (Legitimate indicator)
- Vermillion/Accent: `#FC4A1A` (Phishing indicator, CTA)
- Sunshine: `#F7B733` (Secondary accent)
- Clean/Background: `#DFDCE3`

## Project Structure

```
src/
├── components/          # UI components dengan CSS Modules
├── hooks/              # Custom React hooks
├── utils/              # Utility functions
├── types.ts            # TypeScript interfaces & types
├── App.tsx             # Root component
├── index.css           # Global styles & CSS custom properties
└── main.tsx            # Entry point

tests/                  # Test files
```

## Available Commands

```bash
npm run dev        # Start development server
npm run build      # Build for production
npm run preview    # Preview production build
npm run test       # Run all tests (single run)
npm run test:watch # Run tests in watch mode
npm run lint       # TypeScript type checking
```

## Getting Started

1. Install dependencies:
   ```bash
   npm install
   ```

2. Start development server:
   ```bash
   npm run dev
   ```

3. Run tests:
   ```bash
   npm run test
   ```
