# DiscDockNet Project Instructions

- Project: DiscDockNet, based on Guner et al., Biomedicines 2026, 14, 983.
- Backend: FastAPI in `/backend`.
- Frontend: React + Vite + TypeScript + Tailwind in `/frontend`.
- Docking scores are model-dependent estimates. Never present them as evidence of efficacy and never compare raw energies across different targets.
- Always show ligand efficiency and the target confidence tag next to docking scores.
- Always display this disclaimer in the UI: "Docking scores are model-dependent estimates and do not establish pharmacological activity. Hypothesis-generating only."
- Never hardcode the API URL. Use the `VITE_API_URL` environment variable in the frontend.
- Never invent or fabricate docking numbers. Data must come from the paper's reported values or real docking runs.
- Write tests for every new function.
- Explain what changed after each edit.
