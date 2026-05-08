# Tech Stack

## Framework & Build
- React 18 + TypeScript
- Vite (build tool & dev server)
- CSS Modules untuk component styling
- CSS Custom Properties untuk color palette di `src/index.css`

## HTTP & API
- Fetch API atau Axios untuk komunikasi ke ML_API
- `AbortController` untuk timeout 15 detik

## Testing
- Vitest — unit & integration tests
- fast-check — property-based testing (minimum 100 iterasi per property)
- Setiap property test diberi komentar: `// Feature: phishing-detector, Property {N}: {property_text}`

## Common Commands
```bash
npm run dev        # Start development server
npm run build      # Build for production
npm run preview    # Preview production build
npm run test       # Run all tests (single run)
npm run lint       # Lint code
```

> Untuk test single run (non-watch): `npx vitest run`
