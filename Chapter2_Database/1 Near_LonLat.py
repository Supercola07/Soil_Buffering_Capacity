#%%
import numpy as np
import pandas as pd
from Global_variables import PATH
from IPython.display import display
from sklearn.neighbors import BallTree



def Near_soil():
    df = pd.read_excel(PATH + '\\0_Database\\coord.xlsx', sheet_name='Station', header=0)
    df = df[['Station','Lon','Lat','Region','Region_name']]
    total_sample = pd.read_csv(f'F:\\APSIM_Database_0.1deg\\0.Samples\\Soil_Tiffs\\Sum_1m.csv', header=0)
    total_sample = total_sample[['Lon_Lat','Lon','Lat']]
    sw = pd.read_csv(f'F:\\APSIM_Database_0.1deg\\0.Samples\\SM_samples.csv', header=0)
    total_sample = pd.merge(total_sample, sw[['Lon_Lat','SM_Raster']], on='Lon_Lat', how='left')
    total_sample = total_sample[total_sample['SM_Raster']=='T']
    total_sample.reset_index(drop=True,inplace=True)
    grid_coords_rad = np.radians(total_sample[['Lat','Lon']].values) 
    point_coords_rad = np.radians(df[['Lat', 'Lon']].values)
    tree = BallTree(grid_coords_rad, metric='haversine') 
    distances_rad, indices = tree.query(point_coords_rad, k=1)
    distances_km = distances_rad * 6371.0 
    df['Lon_Lat'] = total_sample.iloc[indices.flatten()]['Lon_Lat'].values
    df['Match_Distance_km'] = distances_km.flatten()
    display(df.head(50))
    df.to_csv(f'C:\\Users\\74930\\Desktop\\coord.csv', header=True, sep=',', index=False)


if __name__ == '__main__':
    Near_soil()