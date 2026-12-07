"""Notebook-compatible preprocessing shared by training and UI. No server or UI imports."""
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent
DATA_PATH = ROOT / 'pakistan_used_cars_clean.csv'
MODEL_PATH = ROOT / 'car_price_model.joblib'
MODELS = ('Alto', 'Civic', 'City IVTEC', 'Corolla GLI', 'Cultus VXR', 'Mehran VXR')
FUELS = ('Petrol', 'CNG')
REFERENCE_YEAR = 2020
FEATURES = ['Age', 'KM_k', 'CNG', 'Model_City IVTEC', 'Model_Civic', 'Model_Corolla GLI', 'Model_Cultus VXR', 'Model_Mehran VXR']

def filtered_cars(path=DATA_PATH):
    df = pd.read_csv(path)
    names = ['Mehran VXR','Alto','Cultus VXR','City IVTEC','Civic VTi Oriel Prosmatec','Corolla GLI']
    cars = df[df['Model'].isin(names) & (df['Transaction Type']=='Cash') & df['Year'].between(2005,2018) & df['Fuel'].isin(FUELS) & df['Price_lakh'].between(1,40) & df['KMs Driven'].between(1000,300000)].copy()
    cars['Model'] = cars['Model'].replace({'Civic VTi Oriel Prosmatec':'Civic'})
    cars['KM_k'] = cars['KMs Driven']/1000
    cars['CNG'] = (cars['Fuel']=='CNG').astype(int)
    if not (cars['Age'] == REFERENCE_YEAR-cars['Year']).all():
        raise ValueError('Dataset Age does not match Lab06 reference year')
    return cars, len(df)

def input_row(model, year, mileage, fuel):
    if model not in MODELS or fuel not in FUELS or not 2005<=year<=2018 or not 1000<=mileage<=300000:
        raise ValueError('Unsupported car inputs')
    return pd.DataFrame([[REFERENCE_YEAR-year, mileage/1000, int(fuel=='CNG'), *[int(model==col[6:]) for col in FEATURES[3:]]]],columns=FEATURES)
