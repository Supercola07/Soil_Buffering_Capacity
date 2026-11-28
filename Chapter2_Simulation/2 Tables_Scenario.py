#%%
import gc
import numpy as np
import pandas as pd
from scipy.stats import norm
from scipy.stats import pearsonr
from scipy.stats import rankdata
from Global_variables import PATH
from joblib import Parallel, delayed
from Global_variables import SSP_GCM
from Global_variables import STATIONS
from Global_variables import creat_file
from scipy.ndimage import gaussian_filter1d

def drought(df):
    def SI_ecdf(values):
        n = len(values)
        ranks = rankdata(values, method='average')
        cdf = (ranks - 0.44) / (n + 0.12)
        si = norm.ppf(cdf)
        return si
    def drought_years(df):
        indexs0 = df[(df['SPEI']>=-0.5)].index
        indexs1 = df[(df['SPEI']<0.5)&(df['SPEI']>=-0.5)].index
        indexs2 = df[(df['SPEI']<-0.5)&(df['SPEI']>-1.5)].index
        indexs3 = df[(df['SPEI']<=-1.5)].index
        df.loc[indexs0,'drought'] = 'no'
        df.loc[indexs1,'drought'] = 'nm'
        df.loc[indexs2,'drought'] = 'md'
        df.loc[indexs3,'drought'] = 'ed'
        return df
    def drought_times(df,hist=(1975,2014),futu=(2025,2064)):
        years = df['year'].values if 'year' in df.columns else df.index.values
        out = {}
        for period,(start,end) in [('hist',hist),('futu',futu)]:
            mask = (years >= start) & (years <= end)
            values = df.loc[mask,'drought']
            out[f'ed_times_{period}'] = int((values == 'ed').sum())
            out[f'md_times_{period}'] = int((values == 'md').sum())
        del df,years,values
        return out
    def drought_yield(df,hist=(1975,2014),futu=(2025,2064)):
        years = df['year'].values if 'year' in df.columns else df.index.values
        out = {}
        for period,(start,end) in [('hist',hist),('futu',futu)]:
            period_df = df.loc[(years >= start) & (years <= end)]
            for cat in ['ed','md','nm']:
                values = period_df.loc[period_df['drought'] == cat,'yield'].values
                out[f'{period}_{cat}_yield'] = float(np.nanmean(values)) if len(values) else np.nan
        del df,years,period_df,values
        return out

    d = df.copy()
    data = pd.DataFrame()
    name = 'SPEI'
    values = d['delta'].values.astype(float) # 'delta' is the difference between precipitation and potential evapotranspiration calculated by APSIM.
    d['SPEI'] = SI_ecdf(values)
    d = drought_years(d)
    data.loc[name,'corr'] = pearsonr(d['SPEI'],d['yield'])[0]
    times = drought_times(d)
    data.loc[name,'hist_ed_times'] = times['ed_times_hist']
    data.loc[name,'hist_md_times'] = times['md_times_hist']
    data.loc[name,'futu_ed_times'] = times['ed_times_futu']
    data.loc[name,'futu_md_times'] = times['md_times_futu']
    yields = drought_yield(d)
    data.loc[name,'hist_ed_yield'] = np.round(yields['hist_ed_yield'],1)
    data.loc[name,'hist_md_yield'] = np.round(yields['hist_md_yield'],1)
    data.loc[name,'hist_nm_yield'] = np.round(yields['hist_nm_yield'],1)
    data.loc[name,'futu_ed_yield'] = np.round(yields['futu_ed_yield'],1)
    data.loc[name,'futu_md_yield'] = np.round(yields['futu_md_yield'],1)
    data.loc[name,'futu_nm_yield'] = np.round(yields['futu_nm_yield'],1)
    columns = list(data.columns.values)
    data['types'] = data.index.values
    data.reset_index(inplace=True,drop=True)
    data = data[['types'] + columns]
    del df
    return d,data
def Station_Table(scenario,station):
    df = pd.read_csv(PATH + f'\\2_Chapter2_Simulation\\{scenario}\\{station}.Report.csv',header=0)
    df = df[['Year','Stage','StageName','Biomass','Yield',
             'maxt_mean','mint_mean','radn_mean','rain_sum','delta']]
    df.columns = ['year','stage','stagename','biomass','yield',
                  'maxt','mint','radn','rain','delta']
    years = df.year.values
    df.index = years
    df,df_spei = drought(df)
    df.to_csv(PATH +f'\\2_Chapter2_Tables\\1_Station\\{scenario}\\{station}.csv', header=True, sep=',',index=False)
    df_spei.to_csv(PATH +f'\\2_Chapter2_Tables\\1_SPEI\\{scenario}\\{station}.csv', header=True, sep=',',index=False)
def get_vars():
    vars1 = ['stage','stagename','biomass','yield','maxt','mint','radn','rain','delta','SPEI','drought']
    vars2 = ['biomass','yield','maxt','mint','radn','rain']
    return vars1,vars2
def Sum_Table(scenario,var):
    df = pd.read_excel(PATH + '\\0_Database\\coord.xlsx', sheet_name='Station', header=0)
    df = df[['Station','Lon_Lat','Lon','Lat','Region']]
    stations = df['Station'].values
    df.index = stations
    df['mean_hist'] = np.nan
    df['mean_futu'] = np.nan
    df['cv_hist'] = np.nan
    df['cv_futu'] = np.nan
    years = [str(y) for y in range(1975,2065)]
    years_hist = [str(y) for y in range(1975,2015)]
    years_futu = [str(y) for y in range(2025,2065)]
    for i in stations:
        data = pd.read_csv(PATH +f'\\2_Chapter2_Tables\\1_Station\\{scenario}\\{i}.csv',header=0)
        data['year'] = years
        data.index = years
        values = data.loc[years,var].values
        df.loc[i, years] = values
        try:
            values_hist = data.loc[years_hist,var].values
            values_futu = data.loc[years_futu,var].values
            mean_hist = np.nanmean(values_hist)
            mean_futu = np.nanmean(values_futu)
            std_hist = np.nanstd(values_hist)
            std_futu = np.nanstd(values_futu)
            df.loc[i, 'mean_hist'] = mean_hist
            df.loc[i, 'mean_futu'] = mean_futu
            df.loc[i, 'cv_hist'] = std_hist/mean_hist
            df.loc[i, 'cv_futu'] = std_futu/mean_futu
        except:pass
    df = df.dropna(axis=1)
    df.to_csv(PATH +f'\\2_Chapter2_Tables\\2_Sum\\{scenario}\\{var}.csv', header=True, sep=',',index=False)
def Drought_Table(scenario,var):
    drought = pd.read_csv(PATH +f'\\2_Chapter2_Tables\\2_Sum\\{scenario}\\drought.csv', header=0)
    stations = drought['Station'].values
    drought.index = stations
    data = pd.read_csv(PATH + f'\\2_Chapter2_Tables\\2_Sum\\{scenario}\\{var}.csv', header=0)
    data.index = stations
    df = drought[['Station','Lon','Lat','Region']].copy()
    for p in [0,1]:
        period = ['hist','futu'][p]
        year_st = ['1975','2025'][p]
        year_ed = ['2014','2064'][p]
        for i in stations:
            values = drought.loc[i, year_st:year_ed]
            col_ed   = values.loc[lambda x: x == 'ed'].index
            col_md   = values.loc[lambda x: x == 'md'].index
            col_norm = values.loc[lambda x: x == 'nm'].index
            col_drt  = values.loc[lambda x: (x == 'ed') | (x == 'md')].index
            col_no   = values.loc[lambda x: (x == 'nm') | (x == 'no')].index
            col_mean = values.index
            ed   = {int(y): data.at[i, y] for y in col_ed  }
            md   = {int(y): data.at[i, y] for y in col_md  }
            norm = {int(y): data.at[i, y] for y in col_norm}
            drt  = {int(y): data.at[i, y] for y in col_drt }
            no   = {int(y): data.at[i, y] for y in col_no  }
            mean = {int(y): data.at[i, y] for y in col_mean}
            df.loc[i,f'{period}_ed'     ] = np.nanmean(list(ed.values())  )
            df.loc[i,f'{period}_md'     ] = np.nanmean(list(md.values())  )
            df.loc[i,f'{period}_norm'   ] = np.nanmean(list(norm.values()))
            df.loc[i,f'{period}_drought'] = np.nanmean(list(drt.values()) )
            df.loc[i,f'{period}_no'     ] = np.nanmean(list(no.values())  )
            df.loc[i,f'{period}_mean'   ] = np.nanmean(list(mean.values()))
    df.to_csv(PATH+f'\\2_Chapter2_Tables\\3_Drought\\{scenario}\\{var}.csv', header=True, sep=',', index=False)
def Time_Table(scenario,var,region):
    def smooth_sliding(data, vars):
        indexs = data.index.values
        for v in vars:
            arr = data[f'{v}'].values.astype(float)
            data[f'smooth_{v}'] = gaussian_filter1d(arr, sigma=1)
        for i in indexs: 
            for v in vars:
                d = data[(data.index >= i - 5) & (data.index <= i + 5)]
                data.loc[i, f'sliding_{v}'] = np.mean(d[v].values)
        return data

    df = pd.DataFrame(index=[i for i in range(1975,2065)], columns=['year'])
    data = pd.read_csv(PATH +f'\\2_Chapter2_Tables\\2_Sum\\{scenario}\\{var}.csv', header=0)
    data = data[data['Region'] == region]
    for year in range(1975,2065):
        df.loc[year, 'year'] = year
        values = data[str(year)].values
        values = values[~np.isnan(values)]
        mean = np.mean(values)
        std = np.std(values, ddof=1)
        n = len(values)
        sem = std / np.sqrt(n)
        h = 1.96 * sem  
        c1_lower = np.percentile(values, 5)
        c1_upper = np.percentile(values, 95)
        c2_lower = mean - 1.96 * std 
        c2_upper = mean + 1.96 * std
        c3_lower = mean - h 
        c3_upper = mean + h  
        df.loc[year,'mean'] = mean
        df.loc[year,'std'] = std
        df.loc[year,'std_lower'] = mean - std
        df.loc[year,'std_upper'] = mean + std
        df.loc[year,'c1_lower'] = c1_lower
        df.loc[year,'c1_upper'] = c1_upper
        df.loc[year,'c2_lower'] = c2_lower
        df.loc[year,'c2_upper'] = c2_upper
        df.loc[year,'c3_lower'] = c3_lower
        df.loc[year,'c3_upper'] = c3_upper
    df = smooth_sliding(df, ['mean','std_lower','std_upper','c1_lower','c1_upper','c2_lower','c2_upper','c3_lower','c3_upper'])
    df.to_csv(PATH+f'\\2_Chapter2_Tables\\4_Time\\{scenario}\\Region{region}_{var}.csv', header=True, sep=',', index=False)



# ++++++++++++ Station Tables ++++++++++++
if __name__ == '__main__':
    n_workers = 60
    stations = STATIONS()
    l = SSP_GCM()
    jobs = []
    for scenario in l:
        creat_file(PATH +f'\\2_Chapter2_Tables\\1_Station\\{scenario}')
        creat_file(PATH +f'\\2_Chapter2_Tables\\1_SPEI\\{scenario}')
        for i in stations:
            jobs.append(delayed(Station_Table)(scenario,i))
    Parallel(n_jobs=n_workers, backend='loky', verbose=10)(jobs)
    gc.collect()

# ++++++++++++ Sum Tables ++++++++++++
if __name__ == '__main__':
    n_workers = 60
    l = SSP_GCM()
    vars,_ = get_vars()
    jobs = []
    for scenario in l:
        creat_file(PATH +f'\\2_Chapter2_Tables\\2_Sum\\{scenario}')
        for v in vars:
            jobs.append(delayed(Sum_Table)(scenario,v))
    Parallel(n_jobs=n_workers, backend='loky', verbose=10)(jobs)
    gc.collect()

# ++++++++++++ Drought Tables ++++++++++++
if __name__ == '__main__':
    n_workers = 60
    l = SSP_GCM()
    _,vars = get_vars()
    jobs = []
    for scenario in l:
        creat_file(PATH +f'\\2_Chapter2_Tables\\3_Drought\\{scenario}')
        for v in vars:
            jobs.append(delayed(Drought_Table)(scenario,v))
    Parallel(n_jobs=n_workers, backend='loky', verbose=10)(jobs)
    gc.collect()

# ++++++++++++ Time Tables ++++++++++++
if __name__ == '__main__':
    n_workers = 60
    l = SSP_GCM()
    _,vars = get_vars()
    vars += ['SPEI']
    jobs = []
    for scenario in l:
        creat_file(PATH +f'\\2_Chapter2_Tables\\4_Time\\{scenario}')
        for v in vars:
            for region in [1,2,3,4,5]:
                jobs.append(delayed(Time_Table)(scenario,v,region))
    Parallel(n_jobs=n_workers, backend='loky', verbose=10)(jobs)
    gc.collect()
