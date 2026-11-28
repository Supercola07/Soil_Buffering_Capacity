#%%
import math
import json
import numpy as np
import pandas as pd
from scipy import stats
from APSIM_CV import Run
from APSIM_CV import Generate
from Global_variables import PATH
from IPython.display import display
from joblib import Parallel, delayed
from Global_variables import creat_file
from sklearn.metrics import mean_squared_error


def Get_SIDs(region_name,ID=None):
    if region_name is None:
        cv = pd.read_excel(PATH + '\\1_Chapter1_CV\\C&V_Table.xlsx', sheet_name='CV', header=0)
    else:
        cv = pd.read_excel(PATH + '\\1_Chapter1_CV\\C&V_Table.xlsx', sheet_name=region_name, header=0)
    if ID is None:
        pass
    else:
        if isinstance(ID, list):
            cv = cv[cv['ID'].isin(ID)]
        else:
            cv = cv[cv['ID']==ID]
    sids = cv['SID'].values
    return sids.tolist()
def Work_generate(region_name=None,sid=None):
    def convert(o):
        if isinstance(o, (np.integer,)):
            return int(o)
        elif isinstance(o, (np.floating,)):
            return float(o)
        elif isinstance(o, np.ndarray):
            return o.tolist()
        raise TypeError(f'Object of type {o.__class__.__name__} is not JSON serializable')
    if region_name is None:
        cv = pd.read_excel(PATH + '\\1_Chapter1_CV\\C&V_Table.xlsx', sheet_name='CV', header=0)
    else:
        cv = pd.read_excel(PATH + '\\1_Chapter1_CV\\C&V_Table.xlsx', sheet_name=region_name, header=0)
    cv.index = cv['SID'].values
    cv = cv.drop(columns=['Province'])
    if sid is None:
        sids = cv['SID'].values
    else:
        if isinstance(sid, list):
            sids = sid
        else:
            sids = [sid]
    for i in sids:
        station = cv.loc[i,'Station']
        lonlat = cv.loc[i,'Lon_Lat']
        region = cv.loc[i,'Region']
        year = cv.loc[i,'Year']
        density = cv.loc[i,'Density']
        sowdata = cv.loc[i, 'Sowing'].strftime('%d-%b')
        nt = cv.loc[i,'NT1':'NT9'].values.tolist()
        it = cv.loc[i,'IT1':'IT9'].values.tolist()
        apsim = Generate(station,lonlat,region,year,density=density,sowdate=sowdata,nt=nt,it=it)
        with open(PATH + f'\\1_Chapter1_CV\\2_Simulation\\SID_{i}.apsimx', "w", encoding="utf-8") as f:
            json.dump(apsim, f, indent=2, default=convert)
        del apsim
    print(f'finished_Work_generate_APSIM')
def Work_run(sid):
    Run(PATH + f'\\1_Chapter1_CV\\2_Simulation\\SID_{sid}.apsimx')
def Line(obs, sim):
    linear = stats.linregress(obs, sim)
    head = linear[0] * obs + linear[1]
    ssr = np.sum((head - obs) ** 2)
    obs_mean = np.mean(obs)
    sst = np.sum((obs - obs_mean) ** 2)
    r2 = 1 - ssr / sst
    return r2, linear[0], linear[1], linear[2] 
def R2(y,y_pred):
    ss_res = np.sum((y - y_pred) ** 2)
    ss_tot = np.sum((y - np.mean(y)) ** 2)
    r2 = 1 - (ss_res / ss_tot)
    return r2
def nRMSE(o, s): 
    n = o.shape[0]
    Pi_Oi = s - o
    sumPi_Oi2 = np.sum(Pi_Oi ** 2)
    result = (100 / np.mean(o)) * ((sumPi_Oi2 / n) ** 0.5)
    return str(result)[0:4]
def RMSE(o, s):
    mse = mean_squared_error(o, s)
    result = math.sqrt(mse)
    return str(result)[0:4]
def Accuracy(data):
    df = data.copy()
    res = pd.DataFrame(index=['GP','Yield','C_GP','C_Yield','V_GP','V_Yield'],
                       columns=['R2','nRMSE','RMSE','Mean_OBS','Mean_SIM','Liner'])
    for i in [0,1,2]:
        try:
            text = ''
            if i == 0:
                df = data.copy()
                text = ''
            elif i == 1:
                df = data[data.C_or_V == 'C'].copy()
                text = 'C_'
            elif i == 2:
                df = data[data.C_or_V == 'V'].copy()
                text = 'V_'
            else:pass
            obs_gp, sim_gp = df['Obs_GP'].values, df['Sim_GP'].values
            obs_yield, sim_yield = df['Obs_yield'].values, df['Sim_yield'].values
            _, slope_gp, intercept_gp, _ = Line(obs_gp, sim_gp)
            r2_gp = R2(obs_gp, sim_gp)
            _, slope_yield, intercept_yield, _ = Line(obs_yield, sim_yield)
            r2_yield = R2(obs_yield, sim_yield)
            res.loc[text+'GP','R2'] = round(r2_gp, 4)
            res.loc[text+'GP','nRMSE'] = nRMSE(obs_gp, sim_gp)
            res.loc[text+'GP','RMSE'] = RMSE(obs_gp, sim_gp)
            res.loc[text+'GP','Mean_OBS'] = int(np.mean(obs_gp))
            res.loc[text+'GP','Mean_SIM'] = int(np.mean(sim_gp))
            res.loc[text+'GP','Liner'] = f'y =  {str(slope_gp)[0:5]}x + {str(intercept_gp)[0:5]}'
            res.loc[text+'Yield','R2'] = round(r2_yield, 4)
            res.loc[text+'Yield','nRMSE'] = nRMSE(obs_yield, sim_yield)
            res.loc[text+'Yield','RMSE'] = RMSE(obs_yield, sim_yield)
            res.loc[text+'Yield','Mean_OBS'] = int(np.mean(obs_yield))
            res.loc[text+'Yield','Mean_SIM'] = int(np.mean(sim_yield))
            res.loc[text+'Yield','Liner'] = f'y =  {str(slope_yield)[0:5]}x + {str(intercept_yield)[0:5]}'
        except:pass
    return res
def Table(region_name=None,sid=None):
    if region_name is None:
        region_name = 'Sum'
        data = pd.read_excel(PATH + '\\1_Chapter1_CV\\C&V_Table.xlsx', sheet_name='CV', header=0)
    else:
        data = pd.read_excel(PATH + '\\1_Chapter1_CV\\C&V_Table.xlsx', sheet_name=region_name, header=0)
    data.index = data['SID'].values
    data = data.drop(columns=['Province'])
    if sid is None:
        sids = data['SID'].values
    else:
        if isinstance(sid, list):
            sids = sid
        else:
            sids = [sid]
    data = data[data['SID'].isin(sids)]
    data = data[['SID','ID','C_or_V','Year','Density','AN','SM','Runoff','MTT',
                 'Obs_GP','Sim_GP','Obs_yield','Sim_yield','Delta_GP','Delta_yield']]
    for i in sids:
        out = pd.read_csv(PATH+f'\\1_Chapter1_CV\\2_Simulation\\SID_{i}.Report.csv',header=0)
        data.loc[i, 'Sim_GP'] = round(np.max(out['DaysAfterSowing']),0)
        data.loc[i, 'Sim_yield'] = round(np.max(out['Yield']),1)
        data.loc[i, 'Delta_GP'] = round(data.loc[i, 'Obs_GP']-data.loc[i, 'Sim_GP'],0)
        data.loc[i, 'Delta_yield'] = data.loc[i, 'Obs_yield']-data.loc[i, 'Sim_yield']
    creat_file(PATH + '\\1_Chapter1_CV\\3_Tables')
    data.to_csv(PATH + f'\\1_Chapter1_CV\\3_Tables\\{region_name}.csv', header=True, sep=',',index=False)
    result = Accuracy(data)
    # display(data)
    display(result)


# ++++++++++++ Simulation all ++++++++++++
if __name__ == '__main__':
    creat_file(PATH+'\\1_Chapter1_CV\\2_Simulation')
    region_name = None
    sids = Get_SIDs(region_name=region_name)
    Work_generate(region_name=region_name,sid=sids)
    jobs = []
    for i in sids:
        jobs.append(delayed(Work_run)(i,))
    Parallel(n_jobs=60, backend='threading', verbose=1)(jobs)
    Table(region_name=region_name,sid=sids)


# ++++++++++++ Simulation SID ++++++++++++
if __name__ == '__main__':
    region_name = None
    ID = [1]
    sids = Get_SIDs(region_name=region_name,ID=ID)
    Work_generate(region_name=region_name,sid=sids)
    tasks = []
    for i in sids:
        task = delayed(Work_run)(i,)
        tasks.append(task)
    Parallel(n_jobs=30)(tasks)
    Table(region_name=region_name,sid=sids)