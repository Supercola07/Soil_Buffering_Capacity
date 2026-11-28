#%%
import joblib
import numpy as np
import pandas as pd
from Global_variables import PATH
from joblib import Parallel, delayed
from Global_variables import creat_file


def get_soil():
    soil = pd.read_csv(PATH+f'\\2_Chapter2_Database\\Soil_1m.csv', header=0)
    soil['Soil'] = soil['Lon_Lat']
    name = {'SOC(%)':'SOC','AN(ppm)':'AN','CN':'CN','pH':'pH',
            'Sand(%)':'Sand','Silt(%)':'Silt','Clay(%)':'Clay','BD(g/cm3)':'BD',
            'LL(mm/mm)':'LL','DUL(mm/mm)':'DUL','SAT(mm/mm)':'SAT','KS(mm/day)':'KS'}
    soil = soil[['Soil']+list(name.keys())].rename(columns=name)
    return soil
def Work(i, station, soil, scenario,  region, drought, cols1, cols2, t1, t2):
    base = joblib.load(PATH+f'\\2_Chapter2_Database\\Base_information\\{scenario}\\{station}.pkl')
    d_ol = pd.read_csv(PATH + f'\\2_Chapter2_Tables\\1_Station\\{scenario}\\{station}.csv', header=0)
    d_ol['sowday'] = pd.to_datetime(base['sow_date'], format='%d-%b').dayofyear
    d_ol['density'] = base['density']
    d_ol = d_ol[cols2+['drought']]
    d_ol = d_ol[(d_ol['year']>=t1)&(d_ol['year']<=t2)]
    d = pd.read_csv(PATH + f'\\3_Chapter3_Simulation\\{scenario}\\Region{region}\\{station}_{soil}.Report.csv', header=0)
    d['sowday'] = pd.to_datetime(base['sow_date'], format='%d-%b').dayofyear
    d['density'] = base['density']
    d = d[cols1]
    d.columns = cols2
    d = d[(d['year']>=t1)&(d['year']<=t2)]
    if drought=='drt':
        years = d_ol[(d_ol['drought']=='ed')|(d_ol['drought'] == 'md')]['year'].values
    elif drought=='no':
        years = d_ol[(d_ol['drought']=='nm')|(d_ol['drought'] == 'no')]['year'].values
    elif drought=='mean':
        years = d_ol['year'].values
    else:
        years = d_ol[(d_ol['drought']==drought)]['year'].values
    d = d[d['year'].isin(years)]
    values = {}
    for var in cols2[1:]:
        values[var] = np.nanmean(d[var]).round(3)
    return i, values
def Dataset(region,period,drought):
    df = pd.read_csv(PATH+f'\\3_Chapter3_Samples\\Region{region}_samples.csv', header=0)
    indexs = df['Index'].values
    df.index = indexs
    cols1 = ['Year','Yield','density','sowday','maxt_mean','mint_mean','radn_mean','rain_sum']
    cols2 = ['year','yield','density','sowday','maxt','mint','radn','rain']
    (t1,t2) = {'hist':(1975,2014),'futu':(2025,2064)}[period]
    jobs = []
    for i in indexs:
        station=df.loc[i,'Station']
        soil=df.loc[i,'Soil']
        scenario = df.loc[i,'Scenario']
        jobs.append(delayed(Work)(i,station,soil,scenario,region,drought,cols1,cols2,t1,t2))
    results = Parallel(n_jobs=60, backend='loky', verbose=1)(jobs)
    res = pd.DataFrame([v for _, v in results], index=[i for i, _ in results], columns=cols2[1:])
    df[cols2[1:]] = res
    soil = get_soil()
    df = df.merge(soil, on='Soil', how='left', validate='many_to_one')
    creat_file(PATH + f'\\3_Chapter3_Soil_buffer\\1_Dataset\\Scenario')
    df.to_csv(PATH + f'\\3_Chapter3_Soil_buffer\\1_Dataset\\Scenario\\Region{region}_{period}_{drought}.csv', header=True, sep=',', index=False)
    print(f'finished Region{region}_{period}_{drought}')
def Table(region,drought):
    def get_delta(region,period,drought):
        no = pd.read_csv(PATH + f'\\3_Chapter3_Soil_buffer\\1_Dataset\\Scenario\\Region{region}_{period}_no.csv', header=0)
        drt = pd.read_csv(PATH + f'\\3_Chapter3_Soil_buffer\\1_Dataset\\Scenario\\Region{region}_{period}_{drought}.csv', header=0)
        df = no.copy()
        for v in ['yield','maxt','mint','radn','rain']:
            df[v] = drt[v]-no[v]
        return df
    hist = get_delta(region,'hist',drought)
    hist.insert(8, 'Period', 0)
    futu = get_delta(region,'futu',drought)
    futu.insert(8, 'Period', 1)
    df = pd.concat((hist,futu),axis=0)
    df.reset_index(inplace=True,drop=True)
    df['Index']=df.index.values
    df.to_csv(PATH + f'\\3_Chapter3_Soil_buffer\\1_Dataset\\Region{region}_{drought}.csv', header=True, sep=',', index=False)
    print(f'finished Region{region}_{drought}')


# ++++++++++++ Dataset ++++++++++++
if __name__ == '__main__':
    for region in [1,2,3,4,5]:
        for period in ['hist','futu']:
            for drought in ['ed','md','nm','drt','no','mean']:
                Dataset(region,period,drought)


# ++++++++++++ Training Tables ++++++++++++
if __name__ == '__main__':
    for region in [1,2,3,4,5]:
        for drought in ['ed','md','drt']:
            Table(region,drought)