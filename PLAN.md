# thermo-api — Open Thermodynamics API

## What it is

A public REST API exposing production-grade thermodynamic property calculations:
equations of state, VLE flash, activity coefficients, transport correlations,
reactor design, and separation unit sizing. Backed by two validated Python
libraries (`chemeng-toolkit` and `sepflows`) with 90%+ test coverage.

Think **CoolProp-as-a-service** — no install, no license, one `curl` call.

---

## MVP scope (Weekend 1)

Ship a FastAPI service with these endpoint groups:

| Group | Endpoints | Backed by |
|-------|-----------|-----------|
| **EOS** | Peng-Robinson, van der Waals | `chemeng.thermodynamics.eos` |
| **Activity** | Wilson, NRTL, UNIQUAC | `chemeng.thermodynamics.activity` |
| **Flash** | PT-flash, PH-flash, flash drum, sensitivity sweep | `chemeng.thermodynamics.flash` + `sepflows.flash` |
| **Transport** | Dittus-Boelter, Churchill-Bernstein, Nusselt condensation, Sherwood, penetration theory, Darcy-Weisbach, Ergun | `chemeng.transport` |
| **Kinetics** | Arrhenius rate, Arrhenius fit | `chemeng.kinetics.arrhenius` |
| **Separations** | McCabe-Thiele (data only), Kremser absorber/stripper, shortcut distillation (DSTWU), CO2 capture sizing, cryogenic ASU | `chemeng.separations` + `sepflows` |
| **Properties** | Antoine pressure, bubble/dew point, relative volatility, species database | `sepflows.utils.thermodynamics` + `sepflows.constants` |

Every endpoint returns JSON with full units, convergence metadata, and input echo.

### What does NOT ship in Weekend 1

- AI natural-language query layer (Weekend 2)
- Interactive playground UI (Weekend 2)
- User accounts / API keys (Weekend 3 if needed)
- Rigorous MESH distillation column via API (complex state; deferred)

---

## Tech stack

| Layer | Choice | Why |
|-------|--------|-----|
| **Framework** | FastAPI 0.115+ | Auto OpenAPI docs, Pydantic validation, async, fastest Python API framework |
| **Validation** | Pydantic v2 | Strict schemas, JSON serialization, self-documenting |
| **Compute** | chemeng-toolkit + sepflows | Already validated, 90%+ coverage, strict types |
| **Server** | Uvicorn | ASGI, production-ready |
| **Testing** | pytest + httpx | Async test client for FastAPI |
| **Types** | mypy --strict | Match upstream library standards |
| **Lint** | ruff | Fast, already used in upstream |
| **Deploy** | Railway | Free tier, Dockerfile support, custom domains |
| **CI** | GitHub Actions | Lint + test + type-check on push |

---

## Deployment strategy

1. **Dockerfile**: multi-stage build, slim Python base, pip install from GitHub URLs
2. **Railway**: connect GitHub repo, auto-deploy on push to `main`
3. **Domain**: `thermo-api.up.railway.app` (free) or custom domain later
4. **Health check**: `GET /health` returns `{"status": "ok"}`

---

## Distribution plan

### Target communities (first 2 weeks)

1. **r/ChemicalEngineering** (~40k members)
   - Post: "I built a free, open thermodynamics API — Peng-Robinson, VLE flash,
     activity coefficients, transport correlations. No install, no license. Feedback welcome."
   - Flair: Resource / Tool

2. **r/EngineeringStudents** (~300k members)
   - Post: "Free API for engineering calculations — flash drums, heat transfer
     correlations, distillation design. Built it for my ChemEng coursework,
     thought others might find it useful."

3. **Hacker News** (Show HN)
   - Title: "Show HN: Open Thermodynamics API — Peng-Robinson, VLE, transport
     correlations via REST"
   - Angle: engineering APIs, open science, validated against textbook data

### Secondary channels

- Imperial ChemEng year group chats (WhatsApp/Discord)
- ChemEng Discord servers
- Twitter/X with demo GIFs of curl calls
- LinkedIn post with technical writeup

### What to say

Lead with the problem: "Every ChemEng student has written the same Antoine
equation solver 50 times. Every engineer has copy-pasted Dittus-Boelter from
Perry's into a spreadsheet. This API gives you validated, tested implementations
in one HTTP call."

---

## Success metrics

| Metric | Week 1 | Week 2 |
|--------|--------|--------|
| Unique API callers | 10+ | 25+ |
| Total API calls | 100+ | 500+ |
| GitHub stars | 5+ | 15+ |
| Reddit post upvotes | 10+ | — |
| Bug reports (shows real usage) | 1+ | 3+ |

---

## Endpoint reference

### EOS
- `POST /eos/peng-robinson` — Z-factor, molar volume, fugacity coefficient
- `POST /eos/van-der-waals` — same outputs, simpler model

### Activity coefficients
- `POST /activity/wilson` — Wilson model γ values
- `POST /activity/nrtl` — NRTL model γ values
- `POST /activity/uniquac` — UNIQUAC model γ values

### Flash calculations
- `POST /flash/pt` — isothermal flash (chemeng-toolkit)
- `POST /flash/ph` — pressure-enthalpy flash
- `POST /flash/drum` — sepflows flash drum
- `POST /flash/drum/sensitivity` — temperature sweep

### Transport
- `POST /transport/heat-transfer/dittus-boelter`
- `POST /transport/heat-transfer/churchill-bernstein`
- `POST /transport/heat-transfer/nusselt-condensation`
- `POST /transport/mass-transfer/sherwood`
- `POST /transport/mass-transfer/penetration-theory`
- `POST /transport/pressure-drop/darcy-weisbach`
- `POST /transport/pressure-drop/ergun`

### Kinetics
- `POST /kinetics/arrhenius-rate`
- `POST /kinetics/arrhenius-fit`

### Separations
- `POST /separations/mccabe-thiele`
- `POST /separations/kremser/absorber`
- `POST /separations/kremser/stripper`
- `POST /separations/distillation/shortcut`
- `POST /separations/co2-capture`
- `POST /separations/asu`

### Properties
- `GET  /properties/species` — list all available species
- `GET  /properties/species/{name}` — all properties for a species
- `POST /properties/antoine` — saturation pressure at T
- `POST /properties/bubble-point` — bubble-point temperature
- `POST /properties/dew-point` — dew-point temperature
- `POST /properties/relative-volatility` — αij at given T, P
