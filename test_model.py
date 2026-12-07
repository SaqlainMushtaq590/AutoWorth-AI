import unittest
from fastapi.testclient import TestClient
from main import app
from model_core import MODELS,FUELS,input_row,MODEL_PATH
import joblib

EXAMPLE={'model':'Civic','year':2016,'mileage':60000,'fuel':'Petrol'}
class Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle=joblib.load(MODEL_PATH)
        cls.context=TestClient(app)
        cls.client=cls.context.__enter__()
    @classmethod
    def tearDownClass(cls): cls.context.__exit__(None,None,None)
    def test_metadata(self):
        self.assertEqual(self.client.get('/health').json(),{'status':'ok','model_loaded':True})
        m=self.client.get('/metadata').json()['metrics']
        self.assertEqual(m['n_rows'],3828)
        self.assertAlmostEqual(m['test_r2'],.8972294051164721,8)
        self.assertAlmostEqual(m['test_mae'],1.2432408593202762,8)
        self.assertAlmostEqual(m['test_rmse'],1.8308855534667845,8)
        self.assertEqual(len(self.client.get('/diagnostics').json()),766)
    def test_prediction_and_breakdown_108_combinations(self):
        for model in MODELS:
            for fuel in FUELS:
                for year in [2005,2012,2018]:
                    for mileage in [1000,60000,300000]:
                        r=self.client.post('/predict',json=dict(model=model,year=year,mileage=mileage,fuel=fuel))
                        self.assertEqual(r.status_code,200,r.text)
                        b=r.json(); exact=float(self.bundle['model'].predict(input_row(model,year,mileage,fuel))[0])
                        self.assertEqual(b['usable'],1<=exact<=40)
                        if b['usable']:
                            self.assertAlmostEqual(b['predicted_lakh'],exact,10)
                            self.assertAlmostEqual(sum(p['contribution_lakh'] for p in b['breakdown']),exact,10)
                        else:
                            self.assertIsNone(b['predicted_lakh']); self.assertEqual(b['breakdown'],[])
    def test_invalid_input(self):
        for changes in [{'year':2026},{'year':'2016'},{'mileage':0},{'mileage':1.2},{'model':'Unknown'},{'fuel':'Diesel'},{'unknown':1},{'year':True}]:
            self.assertEqual(self.client.post('/predict',json=EXAMPLE|changes).status_code,422)
    def test_compare(self):
        a=EXAMPLE; b=EXAMPLE|{'model':'Corolla GLI','year':2012}
        result=self.client.post('/compare',json={'car_a':a,'car_b':b}).json()
        self.assertAlmostEqual(result['difference_lakh'],abs(result['car_a']['predicted_lakh']-result['car_b']['predicted_lakh']),10)
        self.assertEqual(self.client.post('/compare',json={'car_a':a,'car_b':a}).json()['higher'],'equal')
        result=self.client.post('/compare',json={'car_a':a,'car_b':{'model':'Alto','year':2005,'mileage':300000,'fuel':'CNG'}}).json()
        self.assertIsNone(result['difference_lakh'])
    def test_docs(self):
        self.assertEqual(self.client.get('/docs').status_code,200)
        self.assertEqual(self.client.get('/redoc').status_code,200)
        self.assertIn('/predict',self.client.get('/openapi.json').json()['paths'])
if __name__=='__main__': unittest.main(verbosity=2)
