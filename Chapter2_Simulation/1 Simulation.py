#%%
import gc
import json
import numpy as np
from APSIM_NG import Run
from APSIM_NG import Generate
from Global_variables import PATH
from joblib import Parallel, delayed
from Global_variables import SSP_GCM
from Global_variables import STATIONS
from Global_variables import creat_file



def Work_generate(station,scenario):
    def convert(o):
        if isinstance(o, (np.integer,)):
            return int(o)
        elif isinstance(o, (np.floating,)):
            return float(o)
        elif isinstance(o, np.ndarray):
            return o.tolist()
        raise TypeError(f'Object of type {o.__class__.__name__} is not JSON serializable')
    apsim = Generate(station,scenario=scenario,soil_ll=None,if_sw='True',if_sn='True',resetdate=None)
    with open(PATH + f'\\2_Chapter2_Simulation\\{scenario}\\{station}.apsimx', "w", encoding="utf-8") as f:
        json.dump(apsim, f, indent=2, default=convert)
    del apsim
def Work_run(station,scenario):
    Run(PATH + f'\\2_Chapter2_Simulation\\{scenario}\\{station}.apsimx')



# ++++++++++++ Generate APSIM files ++++++++++++
if __name__ == '__main__':
    stations = STATIONS()
    l = SSP_GCM()
    jobs = []
    for scenario in l:
        creat_file(PATH + f'\\2_Chapter2_Simulation\\{scenario}')
        for i in stations:
            jobs.append(delayed(Work_generate)(i,scenario))
    Parallel(n_jobs=60, backend='loky', verbose=1)(jobs)
    gc.collect()


# ++++++++++++ Run APSIM files ++++++++++++
if __name__ == '__main__':
    n_workers = 60
    stations = STATIONS()
    l = SSP_GCM()
    jobs = []
    for scenario in l:
        for i in stations:
            jobs.append(delayed(Work_run)(i,scenario))
    Parallel(n_jobs=n_workers, backend='threading', verbose=5)(jobs)
    gc.collect()