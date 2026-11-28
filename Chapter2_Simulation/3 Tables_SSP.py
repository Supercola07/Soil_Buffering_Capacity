#%%
import gc
import pandas as pd
from Global_variables import PATH
from Global_variables import SSP_GCM
from joblib import Parallel, delayed
from Global_variables import creat_file


def get_vars():
    vars1 = ['stage','stagename','biomass','yield','maxt','mint','radn','rain','delta','SPEI','drought']
    vars2 = ['biomass','yield','maxt','mint','radn','rain']
    return vars1,vars2
def Sum_Table(ssp,var):
    scenario = SSP_GCM(ssp=ssp)
    ids = ['Station','Lon_Lat','Lon','Lat','Region']
    frames = []
    for s in scenario:
        d = pd.read_csv(PATH +f'\\2_Chapter2_Tables\\2_Sum\\{s}\\{var}.csv',header=0)
        frames.append(d)
    data = pd.concat(frames,ignore_index=True)
    ids_cols = [c for c in ids if c in data.columns]
    num_cols = [c for c in data.columns if c not in ids_cols and pd.api.types.is_numeric_dtype(data[c])]
    txt_cols = [c for c in data.columns if c not in ids_cols and c not in num_cols]
    base = data[ids_cols + txt_cols].drop_duplicates('Station')
    if num_cols:
        avg = data.groupby('Station',as_index=False)[num_cols].mean()
        df = base.merge(avg,on='Station',how='left')
    else:
        df = base
    df = df[[c for c in data.columns if c in df.columns]]
    df.to_csv(PATH +f'\\2_Chapter2_Tables\\2_Sum\\SSP{ssp}\\{var}.csv',header=True,sep=',',index=False)
def Drought_Table(ssp,var):
    scenario = SSP_GCM(ssp=ssp)
    ids = ['Station','Lon_Lat','Lon','Lat','Region']
    frames = []
    for s in scenario:
        d = pd.read_csv(PATH +f'\\2_Chapter2_Tables\\3_Drought\\{s}\\{var}.csv',header=0)
        frames.append(d)
    data = pd.concat(frames,ignore_index=True)
    ids_cols = [c for c in ids if c in data.columns]
    num_cols = [c for c in data.columns if c not in ids_cols and pd.api.types.is_numeric_dtype(data[c])]
    txt_cols = [c for c in data.columns if c not in ids_cols and c not in num_cols]
    base = data[ids_cols + txt_cols].drop_duplicates('Station')
    if num_cols:
        avg = data.groupby('Station',as_index=False)[num_cols].mean()
        df = base.merge(avg,on='Station',how='left')
    else:
        df = base
    df = df[[c for c in data.columns if c in df.columns]]
    df.to_csv(PATH +f'\\2_Chapter2_Tables\\3_Drought\\SSP{ssp}\\{var}.csv',header=True,sep=',',index=False)
def Time_Table(ssp,region,var):
    scenario = SSP_GCM(ssp=ssp)
    ids = ['year']
    frames = []
    for s in scenario:
        d = pd.read_csv(PATH +f'\\2_Chapter2_Tables\\4_Time\\{s}\\Region{region}_{var}.csv',header=0)
        frames.append(d)
    data = pd.concat(frames,ignore_index=True)
    ids_cols = [c for c in ids if c in data.columns]
    num_cols = [c for c in data.columns if c not in ids_cols and pd.api.types.is_numeric_dtype(data[c])]
    txt_cols = [c for c in data.columns if c not in ids_cols and c not in num_cols]
    base = data[ids_cols + txt_cols].drop_duplicates('year')
    if num_cols:
        avg = data.groupby('year',as_index=False)[num_cols].mean()
        df = base.merge(avg,on='year',how='left')
    else:
        df = base
    df = df[[c for c in data.columns if c in df.columns]]
    df = df.sort_values('year').reset_index(drop=True)
    df.to_csv(PATH +f'\\2_Chapter2_Tables\\4_Time\\SSP{ssp}\\Region{region}_{var}.csv',header=True,sep=',',index=False)



# ++++++++++++ Sum Tables ++++++++++++
if __name__ == '__main__':
    n_workers = 60
    vars,_ = get_vars()
    jobs = []
    for ssp in [245,585]:
        creat_file(PATH +f'\\2_Chapter2_Tables\\2_Sum\\SSP{ssp}')
        for v in vars:
            jobs.append(delayed(Sum_Table)(ssp,v))
    Parallel(n_jobs=n_workers, backend='loky', verbose=10)(jobs)
    gc.collect()


# ++++++++++++ Drought Tables ++++++++++++
if __name__ == '__main__':
    n_workers = 60
    _,vars = get_vars()
    jobs = []
    for ssp in [245,585]:
        creat_file(PATH +f'\\2_Chapter2_Tables\\3_Drought\\SSP{ssp}')
        for v in vars:
            jobs.append(delayed(Drought_Table)(ssp,v))
    Parallel(n_jobs=n_workers, backend='loky', verbose=10)(jobs)
    gc.collect()


# ++++++++++++ Time Tables ++++++++++++
if __name__ == '__main__':
    n_workers = 60
    _,vars = get_vars()
    vars += ['SPEI']
    jobs = []
    for ssp in [245,585]:
        creat_file(PATH +f'\\2_Chapter2_Tables\\4_Time\\SSP{ssp}')
        for region in [1,2,3,4,5]:
            for v in vars:
                jobs.append(delayed(Time_Table)(ssp,region,v))
    Parallel(n_jobs=n_workers, backend='loky', verbose=10)(jobs)
    gc.collect()