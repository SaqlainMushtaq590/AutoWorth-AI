"""Run once to reproduce Lab06 Task 4–7 and export the trusted Joblib artifact."""
import hashlib
import os
for _name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_name, "1")
from importlib.metadata import version
import joblib
import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import train_test_split
from model_core import DATA_PATH, MODEL_PATH, FEATURES, REFERENCE_YEAR, filtered_cars

PACKAGES = ('scikit-learn','numpy','pandas','scipy','joblib')

def train():
    cars, total = filtered_cars()
    X = pd.get_dummies(cars[['Age','KM_k','CNG','Model']],columns=['Model'],drop_first=True,dtype=int)
    if list(X.columns)!=FEATURES: raise ValueError('Unexpected feature schema')
    y = cars['Price_lakh']
    X_train,X_test,y_train,y_test = train_test_split(X,y,test_size=0.2,random_state=42)
    model = LinearRegression().fit(X_train,y_train)
    pred = model.predict(X_test)
    metrics = {'train_r2':float(r2_score(y_train,model.predict(X_train))), 'test_r2':float(r2_score(y_test,pred)), 'test_mae':float(mean_absolute_error(y_test,pred)), 'test_rmse':float(np.sqrt(mean_squared_error(y_test,pred))), 'n_rows':len(cars),'all_rows':total,'feature_names':FEATURES,'train_rows':len(X_train),'test_rows':len(X_test)}
    diag = cars.loc[X_test.index,['Model','Year','KMs Driven','Fuel','Price_lakh']].copy()
    diag['Predicted_lakh']=pred
    diag['Residual']=diag['Price_lakh']-pred
    diag['AbsError']=diag['Residual'].abs()
    bundle = {'schema_version':1,'model':model,'X_columns':FEATURES,'reference_year':REFERENCE_YEAR,'metrics':metrics,'diagnostics':diag.to_dict(orient='records'),'versions':{p:version(p) for p in PACKAGES},'dataset_sha256':hashlib.sha256(DATA_PATH.read_bytes()).hexdigest()}
    temp=MODEL_PATH.with_suffix('.tmp')
    joblib.dump(bundle,temp,compress=3)
    temp.replace(MODEL_PATH)
    print('Saved:',MODEL_PATH.name,'| R²:',metrics['test_r2'],'| MAE:',metrics['test_mae'],'| test rows:',len(X_test))
    return bundle

if __name__=='__main__': train()
