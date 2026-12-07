"""FastAPI backend: inference only; no model fitting during server startup or requests."""
from contextlib import asynccontextmanager
from importlib.metadata import version
from typing import Literal
import math
import hashlib
import os
# Keep native math-library threads bounded on small cloud instances.
for _name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_name, "1")
from pathlib import Path
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
import joblib
from fastapi import FastAPI, Request
from pydantic import BaseModel, ConfigDict, Field
from model_core import MODEL_PATH, DATA_PATH, MODELS, FUELS, FEATURES, REFERENCE_YEAR, input_row

ModelName = Literal['Alto','Civic','City IVTEC','Corolla GLI','Cultus VXR','Mehran VXR']
FuelName = Literal['Petrol','CNG']

class CarInput(BaseModel):
    model_config = ConfigDict(extra='forbid')
    model: ModelName
    year: int = Field(ge=2005,le=2018,strict=True)
    mileage: int = Field(ge=1000,le=300000,strict=True,description='Odometer reading in kilometers')
    fuel: FuelName

class CompareInput(BaseModel):
    model_config = ConfigDict(extra='forbid')
    car_a: CarInput
    car_b: CarInput

class Contribution(BaseModel):
    component: str
    contribution_lakh: float

class Prediction(BaseModel):
    car: CarInput
    usable: bool
    predicted_lakh: float | None
    predicted_pkr: float | None
    average_error_lakh: float
    price_basis: str = 'Historical Pakistani listings; not current market valuation'
    warning: str | None = None
    breakdown: list[Contribution]

class Comparison(BaseModel):
    car_a: Prediction
    car_b: Prediction
    difference_lakh: float | None
    higher: Literal['car_a','car_b','equal'] | None

@asynccontextmanager
async def lifespan(app):
    if not MODEL_PATH.is_file(): raise RuntimeError('Missing car_price_model.joblib. Run python train_model.py first.')
    # Load only the trusted artifact produced by this project's train_model.py.
    bundle=joblib.load(MODEL_PATH)
    if bundle['schema_version']!=1 or bundle['X_columns']!=FEATURES or bundle['reference_year']!=REFERENCE_YEAR or list(bundle['model'].feature_names_in_)!=FEATURES:
        raise RuntimeError('Incompatible model schema; regenerate with train_model.py')
    if any(version(p)!=v for p,v in bundle['versions'].items()):
        raise RuntimeError('Model dependency version mismatch; regenerate with train_model.py')
    if bundle['dataset_sha256']!=hashlib.sha256(DATA_PATH.read_bytes()).hexdigest():
        raise RuntimeError('Dataset changed; regenerate the model')
    app.state.bundle=bundle
    yield

app=FastAPI(title='AutoWorth-AI API',version='1.0.0',description='Historical used-car price predictions from the Lab06 linear regression model.',lifespan=lifespan)

def calculate(bundle, car: CarInput):
    row=input_row(car.model,car.year,car.mileage,car.fuel)
    model=bundle['model']
    price=float(model.predict(row)[0])
    usable=math.isfinite(price) and 1<=price<=40
    c=dict(zip(FEATURES,model.coef_))
    parts=[('Base value',float(model.intercept_)),('Age effect',float(row.iloc[0]['Age']*c['Age'])),('Mileage effect',float(row.iloc[0]['KM_k']*c['KM_k'])),('Fuel effect',float(row.iloc[0]['CNG']*c['CNG'])),('Model premium',float(c.get('Model_'+car.model,0)))]
    return Prediction(car=car,usable=usable,predicted_lakh=price if usable else None,predicted_pkr=round(price*100000,2) if usable else None,average_error_lakh=bundle['metrics']['test_mae'],warning=None if usable else 'Estimate outside supported historical price range (1–40 lakh).',breakdown=[Contribution(component=k,contribution_lakh=v) for k,v in parts] if usable else [])

STATIC = Path(__file__).resolve().parent / 'static'
app.mount('/static', StaticFiles(directory=STATIC), name='static')

@app.get('/', include_in_schema=False)
def home(): return FileResponse(STATIC / 'index.html')

@app.get('/health')
def health(request: Request): return {'status':'ok','model_loaded':hasattr(request.app.state,'bundle')}

@app.get('/metadata')
def metadata(request: Request):
    b=request.app.state.bundle
    return {'api_version':'1.0.0','models':MODELS,'fuels':FUELS,'year_min':2005,'year_max':2018,'mileage_min':1000,'mileage_max':300000,'reference_year':REFERENCE_YEAR,'metrics':b['metrics'],'price_basis':'historical','dataset_sha256':b['dataset_sha256']}

@app.get('/diagnostics')
def diagnostics(request: Request): return request.app.state.bundle['diagnostics']

@app.post('/predict',response_model=Prediction)
def predict(car:CarInput,request:Request): return calculate(request.app.state.bundle,car)

@app.post('/compare',response_model=Comparison)
def compare(cars:CompareInput,request:Request):
    a=calculate(request.app.state.bundle,cars.car_a); b=calculate(request.app.state.bundle,cars.car_b)
    if not (a.usable and b.usable): return Comparison(car_a=a,car_b=b,difference_lakh=None,higher=None)
    d=a.predicted_lakh-b.predicted_lakh
    return Comparison(car_a=a,car_b=b,difference_lakh=abs(d),higher='equal' if abs(d)<1e-9 else 'car_a' if d>0 else 'car_b')
