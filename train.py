from pathlib import Path
import json, glob, sys
import numpy as np, pandas as pd, joblib
from sklearn.model_selection import train_test_split, KFold, GridSearchCV
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.linear_model import Ridge
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor, HistGradientBoostingRegressor
from sklearn.dummy import DummyRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.inspection import permutation_importance
from scipy.stats import spearmanr
OUT=Path(__file__).resolve().parent
ROOT=Path(sys.argv[1]) if len(sys.argv)>1 else OUT.parent
from artifact_tool import Blob, SpreadsheetFile
def read(pattern):
 f=next(ROOT.glob(pattern)); w=SpreadsheetFile.import_xlsx(Blob.load(str(f))); s=w.worksheets.get_item_at(0); cols=4 if 'personal' in f.name else 5; a=s.get_range_by_indexes(0,0,1339,cols).values; return pd.DataFrame(a[1:],columns=a[0])
a=read('*personal details*.xlsx'); b=read('*Data Price*.xlsx')
for t in [a,b]:
 t.columns=t.columns.str.strip(); t['Policy no.']=t['Policy no.'].str.strip(); assert t['Policy no.'].is_unique
assert set(a['Policy no.'])==set(b['Policy no.'])
d=b.merge(a,on='Policy no.',validate='one_to_one'); d=d.rename(columns={'charges in INR':'charges'}); assert not d.isna().any().any(); assert (d.charges>0).all(); print(d.shape, d.dtypes,flush=True)
d['bmi_group']=pd.cut(d.bmi,[0,18.5,25,30,np.inf],labels=['Underweight','Normal','Overweight','Obese'],right=False).astype(str)
d['age_group']=pd.cut(d.age,[17,29,39,49,59,100],labels=['18-29','30-39','40-49','50-59','60+']).astype(str)
d.to_csv(OUT/'merged_data.csv',index=False)
features=['age','sex','bmi','children','smoker','region']; X=d[features]; y=d.charges
xt,xv,yt,yv=train_test_split(X,y,test_size=.2,random_state=42)
pre=ColumnTransformer([('num',StandardScaler(),['age','bmi','children']),('cat',OneHotEncoder(handle_unknown='ignore',sparse_output=False),['sex','smoker','region'])])
models={'Mean baseline':(DummyRegressor(),{}),'Ridge':(Ridge(),{'model__alpha':[.1,1,10,100]}),'Random forest':(RandomForestRegressor(random_state=42,n_jobs=1),{'model__n_estimators':[100],'model__max_depth':[4,6],'model__min_samples_leaf':[5,10]}),'Gradient boosting':(GradientBoostingRegressor(random_state=42),{'model__n_estimators':[80,150],'model__max_depth':[2,3],'model__learning_rate':[.05,.1],'model__min_samples_leaf':[10]})}
cv=KFold(5,shuffle=True,random_state=42); rows=[]; fits={}
for name,(m,grid) in models.items():
 g=GridSearchCV(Pipeline([('prep',pre),('model',m)]),grid,cv=cv,scoring='neg_root_mean_squared_error',n_jobs=1,refit=True); g.fit(xt,yt); fits[name]=g.best_estimator_; rows.append({'model':name,'cv_rmse':-g.best_score_,'params':g.best_params_}); print(name,rows[-1],flush=True)
winner=min(rows,key=lambda r:r['cv_rmse'])['model']; model=fits[winner]; pred=model.predict(xv)
for r in rows:
 p=fits[r['model']].predict(xv); r.update(test_rmse=float(mean_squared_error(yv,p)**.5),test_mae=float(mean_absolute_error(yv,p)),test_r2=float(r2_score(yv,p)))
joblib.dump(model,OUT/'best_model.joblib'); pd.DataFrame({'policy':d.loc[xv.index,'Policy no.'],'actual':yv,'predicted':pred,'residual':yv-pred}).to_csv(OUT/'test_predictions.csv',index=False)
pi=permutation_importance(model,xv,yv,scoring='neg_root_mean_squared_error',n_repeats=10,random_state=42)
summary={'n':len(d),'train':len(xt),'test':len(xv),'mean':float(y.mean()),'median':float(y.median()),'total':float(y.sum()),'winner':winner,'models':rows,'importance':dict(zip(features,pi.importances_mean.tolist())),'groups':{},'correlations':{c:float(spearmanr(d[c],y).statistic) for c in ['age','bmi','children']}}
for col in ['sex','region','children','bmi_group','smoker','age_group']:
 summary['groups'][col]=d.groupby(col).charges.agg(['count','mean','median','sum']).reset_index().to_dict('records')
summary['bmi_smoker']=d.groupby(['bmi_group','smoker']).charges.agg(['count','mean']).reset_index().to_dict('records'); (OUT/'results.json').write_text(json.dumps(summary,indent=2)); print(json.dumps(summary,indent=2),flush=True)
