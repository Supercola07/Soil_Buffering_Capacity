#%%
import gc
import joblib
import numpy as np
import pandas as pd
from Global_variables import PATH
from joblib import Parallel, delayed
from Global_variables import creat_file
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split


def Accuracy(model, x, y):
    y_pred = model.predict(x)
    ss_res = np.sum((y - y_pred) ** 2)
    ss_tot = np.sum((y - np.mean(y)) ** 2)
    r2 = 1 - (ss_res / ss_tot)
    return r2
def Importances(model,x):
    dataset = pd.DataFrame(list(model.feature_importances_))
    dataset.index = list(x.columns)
    dataset.columns = ['importances']
    dataset.sort_values(by='importances', inplace=True, ascending=False)
    dataset.reset_index(inplace=True, drop=False)
    return dataset
def Fitting_loss(region,drought):
    df = pd.read_csv(PATH + f'\\3_Chapter3_Soil_buffer\\1_Dataset\\Region{region}_{drought}.csv', header=0)
    df.dropna(inplace=True)
    base = ['SSP','Period','density']
    climate = ['maxt','mint','radn','rain']
    soil = ['SOC','AN','CN','pH','Sand','Silt','Clay','BD','LL','DUL','SAT','KS']
    x = df[base+climate+soil]
    y = df['yield'].values/1000
    x_train, x_val, y_train, y_val = train_test_split(x, y, test_size=0.3, random_state=23)
    max_features = {1:0.4,2:0.4,3:0.3,4:0.6,5:0.6}[region]
    model = RandomForestRegressor(random_state=23,n_estimators=200,max_depth=20,min_samples_leaf=5,max_features=max_features,n_jobs=10)
    model.fit(x_train, y_train)
    y_pred = model.predict(x)
    df['yield_RF'] = y_pred
    r2 = Accuracy(model, x_val, y_val)
    importance = Importances(model, x)
    importance['R2'] = r2
    importance['Region'] = region
    print(importance)
    creat_file(PATH + f'\\3_Chapter3_Soil_buffer\\2_Model')
    joblib.dump(model, PATH + f'\\3_Chapter3_Soil_buffer\\2_Model\\Region{region}_{drought}.pkl')
    df.to_csv(PATH + f'\\3_Chapter3_Soil_buffer\\1_Dataset\\Region{region}_{drought}.csv', header=True, sep=',', index=False)
    print(f'finished Region{region}')



# ++++++++++++ Replace model fitting ++++++++++++
if __name__ == '__main__':
    n_workers = 5
    jobs = []
    for region in [1,2,3,4,5]:
        for drought in ['ed','md','drt']:
            jobs.append(delayed(Fitting_loss)(region,drought))
    Parallel(n_jobs=n_workers, backend='loky', verbose=10)(jobs)
    gc.collect()