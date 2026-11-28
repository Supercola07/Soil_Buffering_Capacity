#%%
import os
import numpy as np
import pandas as pd


PATH = 'F:\\Article_Soil_buffering_capacity'


def STATIONS(sheet_name='Station',region=None):
    data = pd.read_excel(PATH + '\\0_Database\\coord.xlsx', sheet_name=sheet_name, header=0)
    if region is None:pass
    elif isinstance(region, list):
        data = data[data.Region.isin(region)]
    else:
        data = data[data['Region']==region]
    stations = data['Station'].values
    stations = list(stations)
    return stations

def GCM():
    l = ['ACC1','ACC2','BCCC','Can1','Can2','CMCS','CNR1','CNR2','CNR3',
         'ECE1','ECE2','FGOA','GFD1','GFD2','GISS','HadG','INM1','INM2',
         'IPSL','MIR1','MIR2','MPI1','MPI2','MTIE','NESM','UKES']
    return l

def SSP_GCM(ssp='all'):
    l = []
    ssp_List = []
    if ssp=='all':
        ssp_List = [245,585]
    else:
        ssp_List = [ssp]
    for s in ssp_List:
        gcm_list = GCM()
        for g in gcm_list:
            l.append(f'SSP{s}_{g}')
    return l

def creat_file(filepath):
    if not os.path.exists(filepath):
        os.makedirs(filepath)
    else:
        pass