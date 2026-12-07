<div align="center">

# AutoWorth-AI

### Know the worth of your drive.

**Intelligent used-car valuation · Machine learning · Premium automotive experience**

`Python` · `FastAPI` · `Scikit-learn` · `Joblib` · `HTML` · `CSS` · `JavaScript` · `Vercel`

[Explore the repository](https://github.com/SaqlainMushtaq590/AutoWorth-AI) · [Developer profile](https://github.com/SaqlainMushtaq590) · [LinkedIn](https://www.linkedin.com/in/saqlain-mushtaq-844312380/)

**Live demo:** Deployment pending.

</div>

---

## Overview

AutoWorth-AI is a machine learning web application for estimating the historical advertised prices of selected used cars in Pakistan. It transforms a multiple linear regression model developed for Machine Learning Lab 06 into an interactive, non-technical user experience.

Choose a vehicle, fuel type, manufacturing year and mileage to receive an estimated value in Pakistani rupees (PKR), an indication of the model's historical average error, and a breakdown of the factors behind the estimate.

> **Important:** Predictions are based on historical listings, not live market prices. They are indicative estimates, not certified vehicle appraisals.

## Features

| Feature | Description |
|---|---|
| Instant valuation | Predictions update when vehicle details change. |
| Interactive controls | Car and fuel dropdowns, year and mileage sliders. |
| Premium interface | Automotive slideshow, local vehicle artwork, dark and light themes. |
| Vehicle comparison | Compare two estimated values side by side. |
| Explainable prediction | Linear-model contributions for age, mileage, fuel and vehicle model. |
| Model insights | Explore mileage effects and optionally view model performance. |
| Saved valuations | Browser-local history with CSV export and clear controls. |
| Responsive design | Layout designed for desktop and mobile screens. |
| REST API | Validated requests and structured JSON responses through FastAPI. |
| Single-service architecture | Frontend and backend share one public origin; on Vercel, FastAPI runs as a Python function. |

## System architecture

```mermaid
flowchart TD
    U[User browser] --> F[HTML CSS JavaScript frontend]
    F -->|HTTP JSON request| A[FastAPI backend]
    A --> P[Input validation and feature encoding]
    P --> M[Trained Joblib regression model]
    M --> A
    A -->|Prediction and explanation| F
    F --> H[Browser-local valuation history]
    D[Historical CSV dataset] --> T[Offline or build-time training]
    T --> M
```

FastAPI serves the frontend at `/` and static assets at `/static`. JavaScript communicates with the same server using relative API paths. The model is loaded once per server or function instance during application startup. Training occurs separately, locally or at deployment build time, not for every prediction.

No Streamlit, external AI API, external image API, separate frontend hosting or API key is required.

## Technology stack

| Layer | Technology |
|---|---|
| Frontend | HTML5, CSS3, JavaScript, Fetch API |
| Backend | FastAPI, Pydantic, Uvicorn |
| Machine learning | Scikit-learn Multiple Linear Regression |
| Data processing | Pandas, NumPy |
| Model persistence | Joblib |
| Validation and testing | Python unittest, FastAPI TestClient |
| History | Browser localStorage |
| Deployment target | Vercel, one FastAPI project |
| Version control | Git, GitHub |

## Machine learning model

The training workflow reproduces the original `Lab06.ipynb` model: filter eligible cash listings, encode categorical variables, split the data into training and testing sets, train a linear regression model and export the model bundle.

| Dataset / training property | Value |
|---|---:|
| Original cleaned listings | 20,484 |
| Filtered eligible listings | 3,828 |
| Training samples | 3,062 |
| Test samples | 766 |
| Split | 80% / 20% |
| Random state | 42 |
| Age reference year | 2020 |
| Target | Advertised price in lakh PKR |

### Supported inputs

| Input | Supported values |
|---|---|
| Vehicle model | Alto, Civic, City IVTEC, Corolla GLI, Cultus VXR, Mehran VXR |
| Manufacturing year | 2005–2018 |
| Mileage | 1,000–300,000 km |
| Fuel | Petrol or CNG |

Age is encoded as `2020 - year`, mileage in thousands of kilometers, fuel as a binary CNG indicator, and vehicle model using one-hot encoding with Alto as the baseline category. The reference year preserves consistency with the training dataset; it is not the current calendar year.

### Held-out model evaluation

| Metric | Result |
|---|---:|
| R² | 0.8972 (89.72% of test-set variance explained) |
| MAE | 1.2432 lakh PKR (about PKR 124,324) |
| RMSE | 1.8309 lakh PKR |

These values describe historical held-out test performance, not guaranteed accuracy on individual cars or today's market. The average error is not a statistical confidence interval.

## Project structure

```text
AutoWorth-AI/
├── main.py                         # FastAPI server and endpoints
├── model_core.py                   # Shared preprocessing and feature schema
├── train_model.py                  # Training and Joblib export
├── car_price_model.joblib          # Serialized model bundle
├── pakistan_used_cars_clean.csv    # Historical training dataset
├── Lab06.ipynb                     # Original ML lab notebook
├── test_model.py                   # Automated backend tests
├── requirements.txt                # Runtime and build dependencies
├── requirements-dev.txt            # Local testing dependencies
├── .python-version                 # Vercel Python version
├── vercel.json                     # FastAPI and build configuration
├── .vercelignore                   # Exclude development-only files
├── setup_windows.bat               # Optional Windows setup helper
├── run_app.bat                     # Optional Windows launcher
├── .gitignore                      # Git exclusions
├── README.md
└── static/
    ├── index.html                  # Frontend structure
    ├── style.css                   # Styling and animation
    ├── app.js                      # Interaction and API calls
    └── assets/
        ├── alto.jpg
        ├── civic.jpg
        ├── city.jpg
        ├── corolla.jpg
        ├── cultus.jpg
        └── mehran.jpg
        └── favicon.svg
```

Vehicle visuals are AI-generated promotional illustrations stored locally, not verified photographs of a particular manufacturing year or trim. The application does not need to download images at runtime. Keep the six JPEG assets in the paths shown above.

## Getting started (Windows)

Prerequisites: Python 3.12, Git (if cloning), and an internet connection for initial dependency installation.

```powershell
git clone https://github.com/SaqlainMushtaq590/AutoWorth-AI.git
cd AutoWorth-AI
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe train_model.py
.\.venv\Scripts\python.exe test_model.py
.\.venv\Scripts\python.exe -m uvicorn main:app --host 127.0.0.1 --port 8000
```

Open [the local application](http://127.0.0.1:8000/). Keep the server terminal running. Swagger documentation is available at [the local API docs](http://127.0.0.1:8000/docs), even if the website does not display a documentation link.

Regenerate the Joblib artifact when the dataset or relevant dependency versions change. Load only model artifacts from a trusted source.

## REST API

| Method | Route | Purpose |
|---|---|---|
| GET | `/` | Web application |
| GET | `/health` | Server and model readiness |
| GET | `/metadata` | Supported inputs and model statistics |
| GET | `/diagnostics` | Historical test-set diagnostic records |
| POST | `/predict` | Estimate a single car's price |
| POST | `/compare` | Compare two vehicles |
| GET | `/docs` | Interactive Swagger documentation |
| GET | `/redoc` | Alternative API documentation |

### Example prediction request

`POST /predict` with `Content-Type: application/json`:

```json
{
  "model": "Civic",
  "year": 2016,
  "mileage": 60000,
  "fuel": "Petrol"
}
```

The original model estimates approximately **PKR 2,001,147** for this example. The response includes the submitted car details, estimated price in lakh and PKR, historical average error, prediction usability, warning (if applicable), price basis and model contribution breakdown. Invalid inputs receive HTTP 422. Estimates outside the supported 1–40 lakh PKR range are marked unusable rather than forced to a plausible-looking number.

### Example comparison request

`POST /compare`:

```json
{
  "car_a": {"model": "Civic", "year": 2016, "mileage": 60000, "fuel": "Petrol"},
  "car_b": {"model": "Corolla GLI", "year": 2012, "mileage": 90000, "fuel": "Petrol"}
}
```

The comparison returns both prediction results, their absolute difference in lakh PKR, and which is estimated higher when both estimates are usable.

## Deployment on Vercel

The repository is configured for a single FastAPI deployment with the website and API on the same domain. No API key, separate frontend service or custom start command is needed.

1. Sign in to [Vercel](https://vercel.com/signup) using GitHub and choose the Hobby plan for personal, non-commercial use.
2. Open [New Project](https://vercel.com/new) and import `SaqlainMushtaq590/AutoWorth-AI`.
3. Use the settings below. Leave install and output directory overrides disabled.
4. Deploy. The build regenerates the trusted model from the CSV using the installed library versions.
5. Open the assigned production URL and verify `/health`, the home page, price predictions, comparison and all vehicle images.
6. Replace `Deployment pending.` in the live demo line above with the actual production URL.

| Setting | Value |
|---|---|
| Project name | `autoworth-ai` (subject to availability) |
| Framework preset | FastAPI |
| Root directory | Repository root (`./`) |
| Python | 3.12, from `.python-version` |
| Build command | `python train_model.py` (from `vercel.json`) |
| Install command | Default |
| Output directory | Default |
| Environment variables | None required |

Native math-library thread defaults are configured in the Python entrypoints. Runtime files include the model, dataset and static assets; local tests and academic materials are excluded from the deployment using `.vercelignore`. Vercel's function size and usage limits still apply. See the [official FastAPI guide](https://vercel.com/docs/frameworks/backend/fastapi).

Do not publish secrets or virtual environments. Before publishing a public repository, confirm permission to redistribute the dataset. Only load trusted Joblib artifacts.

## Testing

```powershell
.\.venv\Scripts\python.exe test_model.py
```

The original backend test suite covers metadata and health, 108 combinations of supported inputs, agreement with the saved regression model, explanation totals, invalid-input rejection, comparison and documentation endpoints. Run the tests again after modifying the application or model. A live deployment should also be checked for successful predictions, static assets, mobile layout, theme switching, browser history and developer links.

## Limitations

- Historical advertised prices are not current market or confirmed transaction prices.
- The model supports only the specified vehicles, years, mileage and fuel types.
- Condition, accident history, location, exact trim and market changes are not explicitly modeled.
- Linear regression may not represent every vehicle or input combination well.
- History is stored in the current browser, not in an authenticated cloud account.
- The educational API has no built-in authentication or rate limiting in the original implementation.
- A remotely hosted site requires internet access, although its vehicle artwork is served locally by the application.

## Developer

**Saqlain Mushtaq**  
BS Software Engineering · The University of Azad Jammu and Kashmir (UAJK)

[GitHub](https://github.com/SaqlainMushtaq590) · [LinkedIn](https://www.linkedin.com/in/saqlain-mushtaq-844312380/) · [Project repository](https://github.com/SaqlainMushtaq590/AutoWorth-AI)

## Acknowledgments

Developed from Machine Learning Lab 06 and the supplied cleaned historical Pakistani used-car advertisements dataset. Vehicle artwork is AI-generated for illustrative purposes. This project is independent of the vehicle manufacturers depicted.

---

<div align="center">

**AutoWorth-AI** · Know the worth of your drive.

</div>
