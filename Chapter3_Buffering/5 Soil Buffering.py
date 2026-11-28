#%%
import gc
import joblib
import numpy as np
import pandas as pd
from Global_variables import PATH
from IPython.display import display
from joblib import Parallel, delayed
from Global_variables import SSP_GCM
from Global_variables import creat_file


def get_soil():
    soil = pd.read_csv(PATH+f'\\2_Chapter2_Database\\Soil_1m.csv', header=0)
    soil['Soil'] = soil['Lon_Lat']
    name = {'SOC(%)':'SOC','AN(ppm)':'AN','CN':'CN','pH':'pH',
            'Sand(%)':'Sand','Silt(%)':'Silt','Clay(%)':'Clay','BD(g/cm3)':'BD',
            'LL(mm/mm)':'LL','DUL(mm/mm)':'DUL','SAT(mm/mm)':'SAT','KS(mm/day)':'KS'}
    soil = soil[['Soil']+list(name.keys())].rename(columns=name)
    return soil
def Predicting_loss(scenario,region,drought):
    def get_data(scenario,region,period,drought):
        data = pd.read_excel(PATH + '\\0_Database\\coord.xlsx', sheet_name=0, header=0)
        data = data[data['Region']==region]
        stations = data['Station'].values
        data.index = stations
        for i in stations:
            base = joblib.load(PATH+f'\\2_Chapter2_Database\\Base_information\\{scenario}\\{i}.pkl')
            data.loc[i,'density'] = base['density']
            data.loc[i,'sowday'] = pd.to_datetime(base['sow_date'], format='%d-%b').dayofyear
        data['SSP']=int(scenario.split('_')[0][3:])
        data['Period']={'hist':0,'futu':1}[period]
        data = data[['Station','Lon_Lat','SSP','Period','density','sowday']]
        df = pd.merge(data[['Station']], data[['Lon_Lat']].rename(columns={'Lon_Lat':'Soil'}), how='cross')
        df = df.merge(data[['Station','SSP','Period','density','sowday']], on='Station', how='left', validate='many_to_one')
        display(df.head(10))
        cols = ['maxt','mint','radn','rain']
        for v in cols:
            name_drought = {'ed':'ed','md':'md','drt':'drought'}[drought]
            d = pd.read_csv(PATH+f'\\2_Chapter2_Tables\\3_Drought\\{scenario}\\{v}.csv', header=0)
            d[f'{period}_delta'] = d[f'{period}_{name_drought}'] - d[f'{period}_no']
            d[v] = d[f'{period}_delta']
            df = df.merge(d[['Station',v]], on='Station', how='left', validate='many_to_one')
        soil = get_soil()
        df = df.merge(soil, on='Soil', how='left', validate='many_to_one')
        return df

    model = joblib.load(PATH + f'\\3_Chapter3_Soil_buffer\\2_Model\\Region{region}_{drought}.pkl')
    base = ['SSP','Period','density']
    climate = ['maxt','mint','radn','rain']
    soil = ['SOC','AN','CN','pH','Sand','Silt','Clay','BD','LL','DUL','SAT','KS']
    for period in ['hist','futu']:
        df = get_data(scenario,region,period,drought)
        x = df[base+climate+soil]
        y_pred = model.predict(x)
        df['yield_RF'] = y_pred.round(4)
        data = df.groupby('Soil').mean()
        data.reset_index(inplace=True,drop=False)
        del data['Station']
        data = data.sort_values('yield_RF', ascending=False)
        df.to_csv(PATH + f'\\3_Chapter3_Soil_buffer\\3_Prediction\\{scenario}\\Region{region}_{period}_{drought}.csv', header=True, sep=',', index=False)
        data.to_csv(PATH + f'\\3_Chapter3_Soil_buffer\\4_Soil_buffer\\{scenario}\\Region{region}_{period}_{drought}.csv', header=True, sep=',', index=False)
    print(f'finished {scenario} Region{region}')
def Sum(ssp,region,period,drought):
    df = pd.read_excel(PATH + '\\0_Database\\coord.xlsx', sheet_name=0, header=0)
    df = df[df['Region']==region]
    df = df[['Station','Lon_Lat']]
    l = SSP_GCM(ssp=ssp)
    for scenario in l:
        d = pd.read_csv(PATH + f'\\3_Chapter3_Soil_buffer\\3_Prediction\\{scenario}\\Region{region}_{period}_{drought}.csv', header=0)
        d['Lon_Lat'] = d['Soil']
        d[scenario] = d['yield_RF']
        df = df.merge(d[['Station', 'Lon_Lat', scenario]],on=['Station','Lon_Lat'], how='left', validate='one_to_one')
    df['yield_RF'] = df.loc[:, l[0]:l[-1]].mean(axis=1)
    df.to_csv(PATH + f'\\3_Chapter3_Soil_buffer\\3_Prediction\\SSP{ssp}\\Region{region}_{period}_{drought}.csv', header=True, sep=',', index=False)
    l = SSP_GCM(ssp=ssp)
    df = pd.read_excel(PATH + '\\0_Database\\coord.xlsx', sheet_name=0, header=0)
    df = df[df['Region']==region]
    df['Soil'] = df['Lon_Lat']
    df = df[['Soil']]
    for scenario in l:
        d = pd.read_csv(PATH + f'\\3_Chapter3_Soil_buffer\\4_Soil_buffer\\{scenario}\\Region{region}_{period}_{drought}.csv', header=0)
        d[scenario] = d['yield_RF']
        df = df.merge(d[['Soil',scenario]], on='Soil', how='left', validate='many_to_one')
    df['yield_RF'] = df.loc[:, l[0]:l[-1]].mean(axis=1)
    df = df.sort_values('yield_RF', ascending=False)
    soil = get_soil()
    df = df.merge(soil, on='Soil', how='left', validate='many_to_one')
    df.to_csv(PATH + f'\\3_Chapter3_Soil_buffer\\4_Soil_buffer\\SSP{ssp}\\Region{region}_{period}_{drought}.csv', header=True, sep=',', index=False)
def Soil_sort_loss(region):
    df = pd.read_csv(PATH + f'\\3_Chapter3_Soil_buffer\\4_Soil_buffer\\SSP245\\Region{region}_hist_drt.csv', header=0)
    df = df[['Soil']]
    for ssp in [245,585]:
        for period in ['hist','futu']:
            for drought in ['ed','md','drt']:
                d = pd.read_csv(PATH + f'\\3_Chapter3_Soil_buffer\\4_Soil_buffer\\SSP{ssp}\\Region{region}_{period}_{drought}.csv', header=0)
                d[f'SSP{ssp}_{period}_{drought}'] = d['yield_RF']
                df = df.merge(d[['Soil',f'SSP{ssp}_{period}_{drought}']], on='Soil', how='left', validate='many_to_one')
    cols = df.columns.values.tolist()[1:]
    target = 'SSP585_futu_drt'
    df = df.sort_values(target, ascending=True)
    soil = get_soil()
    df = df.merge(soil, on='Soil', how='left', validate='many_to_one')
    df.insert(1, 'Sort', df.index.values)
    box = pd.qcut(df['Sort'], 10, labels=False) + 1
    df.insert(2, 'box', box)
    data = pd.DataFrame({'col': cols,
                         'SSP': [int(c.split('_')[0][3:]) for c in cols],
                         'Period': [c.split('_')[1] for c in cols],
                         'Drought': [c.split('_')[2] for c in cols]})
    data.index = cols
    for c in cols:
        min = np.mean(df[df['box']==1][c])
        max = np.mean(df[df['box']==10][c])
        delta = max-min
        data.loc[c,'Min'] = min
        data.loc[c,'Max'] = max
        data.loc[c,'Buffer'] = delta
        ssp, period, drought = c.split('_')
        ssp = int(ssp[3:])
        d = pd.read_csv(PATH + f'\\3_Chapter3_Soil_buffer\\3_Prediction\\SSP{ssp}\\Region{region}_{period}_{drought}.csv', header=0)
        data.loc[c,'Baseline'] = np.nanmean(d['yield_RF'])
    df.to_csv(PATH + f'\\3_Chapter3_Soil_buffer\\4_Soil_buffer\\ALL\\Region{region}.csv', header=True, sep=',', index=False)
    data.to_csv(PATH + f'\\3_Chapter3_Soil_buffer\\4_Soil_buffer\\ALL\\Region{region}_information.csv', header=True, sep=',', index=False)
    print(f'finished Region{region}')



# ++++++++++++ Soil buffering (GCM) ++++++++++++
if __name__ == '__main__':
    n_workers = 60
    l = SSP_GCM()
    jobs = []
    for scenario in l:
        creat_file(PATH + f'\\3_Chapter3_Soil_buffer\\3_Prediction\\{scenario}')
        creat_file(PATH + f'\\3_Chapter3_Soil_buffer\\4_Soil_buffer\\{scenario}')
        for region in [1,2,3,4,5]:
            for drought in ['ed','md','drt']:
                jobs.append(delayed(Predicting_loss)(scenario,region,drought))
    Parallel(n_jobs=n_workers, backend='loky', verbose=10)(jobs)
    gc.collect()


# ++++++++++++ Soil buffering (SSP) ++++++++++++
if __name__ == '__main__':
    n_workers = 50
    jobs = []
    for ssp in [245,585]:
        creat_file(PATH + f'\\3_Chapter3_Soil_buffer\\3_Prediction\\SSP{ssp}')
        creat_file(PATH + f'\\3_Chapter3_Soil_buffer\\4_Soil_buffer\\SSP{ssp}')
        for region in [1,2,3,4,5]:
            for period in ['hist','futu']:
                for drought in ['ed','md','drt']:
                    jobs.append(delayed(Sum)(ssp,region,period,drought))
    Parallel(n_jobs=n_workers, backend='loky', verbose=10)(jobs)
    gc.collect()


# ++++++++++++ Soil sort ++++++++++++
if __name__ == '__main__':
    creat_file(PATH + f'\\3_Chapter3_Soil_buffer\\4_Soil_buffer\\ALL')
    for region in [1,2,3,4,5]:
        Soil_sort_loss(region)