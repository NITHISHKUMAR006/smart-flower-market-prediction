# Contributing

Thank you for helping improve Smart Flower Market Prediction.

## Local setup

1. Use Python 3.10+ and Node.js 18.18+.
2. Follow the root README to create the backend virtual environment and install dependencies.
3. Copy `backend/.env.example` to `backend/.env`.
4. Copy `datasets/flower_prices_template.csv` to `datasets/flower_prices.csv` before testing forecasts.
5. Run the API and frontend in separate terminals.

## Quality checks

From the repository root:

```powershell
.venv\Scripts\Activate.ps1
pip install -r backend/requirements.txt ruff
ruff check backend/app backend/tests
cd backend
pytest
cd ..\frontend
npm install
npm run lint
npm test
npm run build
```

## Pull request expectations

- Keep each commit focused and use an imperative commit message.
- Add or update tests when behavior changes.
- Never commit API keys, private datasets, or generated environment files.
- Document data assumptions and preserve the provenance of market observations.
- Do not describe illustrative values as real market prices.
