#%%
import gc
import json
import numpy as np
import pandas as pd
from APSIM_NG import Run
from APSIM_NG import Generate
from Global_variables import PATH
from joblib import Parallel, delayed
from Global_variables import creat_file


def Work_generate(region,station,soil,scenario):
    def convert(o):
        if isinstance(o, (np.integer,)):
            return int(o)
        elif isinstance(o, (np.floating,)):
            return float(o)
        elif isinstance(o, np.ndarray):
            return o.tolist()
        raise TypeError(f'Object of type {o.__class__.__name__} is not JSON serializable')
    apsim = Generate(station,scenario=scenario,soil_ll=soil,if_sw='True',if_sn='True',resetdate=None)
    with open(PATH + f'\\3_Chapter3_Simulation\\{scenario}\\Region{region}\\{station}_{soil}.apsimx', "w", encoding="utf-8") as f:
        json.dump(apsim, f, indent=2, default=convert)
    del apsim
def Work_run(region,station,soil,scenario):
    Run(PATH + f'\\3_Chapter3_Simulation\\{scenario}\\Region{region}\\{station}_{soil}.apsimx')



# ++++++++++++ Generate APSIM files ++++++++++++
if __name__ == '__main__':
    regions = [1,2,3,4,5]
    jobs = []
    for region in regions:
        df = pd.read_csv(PATH +f'\\3_Chapter3_Samples\\Region{region}_samples.csv',header=0,index_col=0)
        indexs = df.index.values
        for i in indexs:
            station = df.loc[i,'Station']
            soil = df.loc[i,'Soil']
            scenario = df.loc[i,'Scenario']
            creat_file(PATH + f'\\3_Chapter3_Simulation\\{scenario}\\Region{region}')
            jobs.append(delayed(Work_generate)(region,station,soil,scenario))
    print(len(jobs))
    Parallel(n_jobs=60, backend='loky', verbose=1)(jobs)
    gc.collect()


# ++++++++++++ Run APSIM files ++++++++++++
if __name__ == '__main__':
    regions = [1,2,3,4,5]
    jobs = []
    for region in regions:
        df = pd.read_csv(PATH +f'\\3_Chapter3_Samples\\Region{region}_samples.csv',header=0,index_col=0)
        indexs = df.index.values
        for i in indexs:
            station = df.loc[i,'Station']
            soil = df.loc[i,'Soil']
            scenario = df.loc[i,'Scenario']
            jobs.append(delayed(Work_run)(region,station,soil,scenario))
    print(len(jobs))
    n_workers = 60
    Parallel(n_jobs=n_workers, backend='threading', verbose=1)(jobs)
    gc.collect()
