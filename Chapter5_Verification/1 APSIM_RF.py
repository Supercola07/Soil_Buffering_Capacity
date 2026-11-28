#%%
import json
import joblib
import numpy as np
import pandas as pd
from APSIM_NG import Run
from APSIM_NG import Generate
from Global_variables import PATH
from IPython.display import display
from joblib import Parallel, delayed
from Global_variables import creat_file


def Sample():
    def One_region(region):
        df = pd.read_csv(PATH + f'\\3_Chapter3_Samples\\Region{region}_samples.csv', header=0)
        return df.sample(n=300, random_state=23+region)
    df = pd.concat([One_region(region) for region in [1,2,3,4,5]], ignore_index=True)
    df = df[['Index','Region','Station','Lon_Lat','Soil','Scenario','SSP','GCM']]
    return df


def Simulation(df):
    def convert(o):
        if isinstance(o, (np.integer,)):
            return int(o)
        elif isinstance(o, (np.floating,)):
            return float(o)
        elif isinstance(o, np.ndarray):
            return o.tolist()
        raise TypeError(f'Object of type {o.__class__.__name__} is not JSON serializable')
    def Work_generate(region, station, soil, scenario):
        apsim = Generate(station, scenario=scenario, soil_ll=soil, if_sw='True', if_sn='True', resetdate=None)
        f = PATH + f'\\5_Chapter5_Verification\\1_APSIM_RF\\1_Simulation\\{scenario}\\Region{region}\\{station}_{soil}.apsimx'
        with open(f, 'w', encoding='utf-8') as g:
            json.dump(apsim, g, indent=2, default=convert)
    def Work_run(region, station, soil, scenario):
        Run(PATH + f'\\5_Chapter5_Verification\\1_APSIM_RF\\1_Simulation\\{scenario}\\Region{region}\\{station}_{soil}.apsimx')
    jobs = []
    for _, row in df.iterrows():
        region = int(row['Region'])
        station = int(row['Station'])
        soil = row['Soil']
        scenario = row['Scenario']
        creat_file(PATH + f'\\5_Chapter5_Verification\\1_APSIM_RF\\1_Simulation\\{scenario}\\Region{region}')
        jobs.append(delayed(Work_generate)(region, station, soil, scenario))
    Parallel(n_jobs=60, backend='loky', verbose=1)(jobs)
    jobs = []
    for _, row in df.iterrows():
        jobs.append(delayed(Work_run)(int(row['Region']), int(row['Station']), row['Soil'], row['Scenario']))
    Parallel(n_jobs=60, backend='threading', verbose=1)(jobs)


def Table(df):
    soilcols = ['SOC(%)','AN(ppm)','CN','pH','Sand(%)','Silt(%)','Clay(%)',
                'BD(g/cm3)','LL(mm/mm)','DUL(mm/mm)','SAT(mm/mm)','KS(mm/day)']
    soilvars = ['SOC','AN','CN','pH','Sand','Silt','Clay','BD','LL','DUL','SAT','KS']
    base = pd.read_csv(PATH + '\\2_Chapter2_Database\\Base_information.csv',
                       usecols=['Station','density']).set_index('Station')
    soil = pd.read_csv(PATH + '\\2_Chapter2_Database\\Soil_1m.csv', header=0).set_index('Lon_Lat')
    models = {}
    for region in [1,2,3,4,5]:
        for drought in ['ed','md','drt']:
            models[(region,drought)] = joblib.load(
                PATH + f'\\3_Chapter3_Soil_buffer\\2_Model\\Region{region}_{drought}.pkl')
    clim = {}
    def Delta(scenario, var, period, drought):
        key = (scenario, var)
        if key not in clim:
            clim[key] = pd.read_csv(PATH + f'\\2_Chapter2_Tables\\3_Drought\\{scenario}\\{var}.csv',header=0).set_index('Station')
        d = clim[key]
        name = {'ed':'ed','md':'md','drt':'drought'}[drought]
        return d[f'{period}_{name}'] - d[f'{period}_no']
    def Years(scenario, station):
        ol = pd.read_csv(PATH + f'\\2_Chapter2_Tables\\1_Station\\{scenario}\\{station}.csv', header=0)
        return ol
    def Apsim(ol, rep, period):
        t1, t2 = {'hist':(1975,2014),'futu':(2025,2064)}[period]
        o = ol[(ol['year']>=t1) & (ol['year']<=t2)]
        r = rep[(rep['Year']>=t1) & (rep['Year']<=t2)]
        normal = r[r['Year'].isin(o.loc[o['drought'].isin(['nm','no']),'year'].values)]['Yield'].mean()
        out = {}
        for drought in ['ed','md','drt']:
            if drought == 'drt':
                years = o.loc[o['drought'].isin(['ed','md']),'year'].values
            else:
                years = o.loc[o['drought']==drought,'year'].values
            out[drought] = (r[r['Year'].isin(years)]['Yield'].mean() - normal) / 1000
        return out
    def RF(region, drought, row, period):
        scenario = row['Scenario']
        station = int(row['Station'])
        soil_ll = row['Soil']
        ssp = int(row['SSP'])
        per = {'hist':0,'futu':1}[period]
        dens = base.loc[station,'density']
        cl = [Delta(scenario, var, period, drought).loc[station] for var in ['maxt','mint','radn','rain']]
        sv = soil.loc[soil_ll, soilcols].values
        x = pd.DataFrame([[ssp, per, dens] + cl + list(sv)],
                         columns=['SSP','Period','density','maxt','mint','radn','rain'] + soilvars)
        return models[(region,drought)].predict(x)[0]

    rows = []
    for _, row in df.iterrows():
        region = int(row['Region'])
        station = int(row['Station'])
        soil_ll = row['Soil']
        scenario = row['Scenario']
        ol = Years(scenario, station)
        rep = pd.read_csv(PATH + f'\\5_Chapter5_Verification\\1_APSIM_RF\\1_Simulation\\{scenario}\\Region{region}\\{station}_{soil_ll}.Report.csv', header=0)
        out = {'Index': row['Index'], 'Region': region, 'Station': station, 'Lon_Lat': row['Lon_Lat'],
               'Soil': soil_ll, 'Scenario': scenario, 'SSP': row['SSP'], 'GCM': row['GCM']}
        for period in ['hist','futu']:
            apsim = Apsim(ol, rep, period)
            for drought in ['ed','md','drt']:
                rf = RF(region, drought, row, period)
                out[f'APSIM_{period}_{drought}'] = apsim[drought]
                out[f'RF_{period}_{drought}'] = rf
                out[f'Diff_{period}_{drought}'] = rf - apsim[drought]
        rows.append(out)
    out = pd.DataFrame(rows)
    creat_file(PATH + '\\5_Chapter5_Verification\\1_APSIM_RF\\2_Tables')
    out.to_csv(PATH + '\\5_Chapter5_Verification\\1_APSIM_RF\\2_Tables\\RF_APSIM_Loss.csv',header=True, sep=',', index=False, encoding='utf-8-sig')
    display(out.head(10))
    print(out.shape)


# ++++++++++++ RF vs APSIM ++++++++++++
if __name__ == '__main__':
    df = Sample()
    Simulation(df)
    Table(df)
