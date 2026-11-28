#%%
import joblib
import pandas as pd
from Global_variables import PATH
from IPython.display import display
from Global_variables import creat_file


def Sum_1m():
    df = pd.read_excel(PATH + '\\0_Database\\coord.xlsx', sheet_name='Station', header=0)
    df = df[['Station','Lon_Lat','Lon','Lat','Region']]
    soil = pd.read_csv('F:\\APSIM_Database_0.1deg\\0.Samples\\Soil_Tiffs\\Sum_1m.csv',header=0)
    columns = ['Lon_Lat']+list(soil.columns.values[6:])
    soil = soil[columns]
    df = df.merge(soil, on='Lon_Lat', how='left', validate='many_to_one')
    cols = ['SOC(%)','AN(ppm)','CN','pH','Sand(%)','Silt(%)','Clay(%)','BD(g/cm3)','LL(mm/mm)','DUL(mm/mm)','SAT(mm/mm)','KS(mm/day)']
    df[cols] = df[cols].round(4)
    display(df.head(10))
    df.to_csv(PATH +f'\\2_Chapter2_Database\\Soil_1m.csv', header=True, sep=',',index=False)




# ++++++++++++ Soil information ++++++++++++
if __name__ == '__main__':
    Sum_1m()