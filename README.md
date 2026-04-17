# thermo-api

Open REST API for thermodynamic property calculations — made to check my answers during revising.

31 endpoints covering equations of state, VLE flash, activity coefficients, transport correlations, reactor kinetics, and separation unit design. Backed by validated solvers with 90%+ test coverage.

## Quick start

```bash
pip install -e ".[dev]"
uvicorn thermo_api.main:app --reload
# Open http://localhost:8000
```

## Endpoints

| Group | Endpoints |
|-------|-----------|
| **EOS** | Peng-Robinson, van der Waals |
| **Activity** | Wilson, NRTL, UNIQUAC |
| **Flash** | PT-flash, PH-flash, flash drum, sensitivity sweep |
| **Transport** | Dittus-Boelter, Churchill-Bernstein, Nusselt condensation, Sherwood, penetration theory, Darcy-Weisbach, Ergun |
| **Kinetics** | Arrhenius rate, Arrhenius fit |
| **Separations** | McCabe-Thiele, Kremser absorber/stripper, DSTWU shortcut distillation, CO₂ capture sizing, cryogenic ASU |
| **Properties** | Antoine pressure, bubble/dew point, relative volatility, species database |

Interactive docs at `/docs` (Swagger) or `/redoc`.
