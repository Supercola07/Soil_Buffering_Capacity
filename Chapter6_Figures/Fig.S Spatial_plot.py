#%%
import rasterio
import numpy as np
import pandas as pd
import geopandas as gpd
from Global_variables import PATH
from shapely.geometry import Point
from IPython.display import display
from Global_variables import STATIONS
from Global_variables import creat_file
from rasterio.transform import from_origin

def Spatial_SWI_SNI():
    df = pd.read_excel(PATH + '\\0_Database\\coord.xlsx', sheet_name=0, header=0)
    df = df[['Station','Lon','Lat','Region','Region_name','Lon_Lat']].copy()
    df.index = df['Lon_Lat'].values
    for region in [1,2,3,4,5]:
        d = pd.read_csv(PATH + f'\\4_Chapter4_Driving\\1_PCA\\Region{region}.csv',header=0)
        soils = d['Soil'].values
        d.index = soils
        d['SWI_box'] = pd.qcut(d['SWI'], 10, labels=False) + 1
        d['SNI_box'] = pd.qcut(d['SNI'], 10, labels=False) + 1
        for i in soils:
            df.loc[i,'SWI_box'] = d.loc[i,'SWI_box']
            df.loc[i,'SNI_box'] = d.loc[i,'SNI_box']
    geometry = [Point(xy) for xy in zip(df['Lon'], df['Lat'])]
    gdf = gpd.GeoDataFrame(df, geometry=geometry, crs="EPSG:4326")
    creat_file(PATH + f'\\Figures\\Fig.S Spatial_map\\Plot_SWI_SNI')
    gdf.to_file(PATH + f'\\Figures\\Fig.S Spatial_map\\Plot_SWI_SNI\\SWI_SNI.shp', driver='ESRI Shapefile', encoding='utf-8')
    df.to_csv(PATH+f'\\Figures\\Fig.S Spatial_map\\Plot_SWI_SNI\\SWI_SNI.csv', header=True, sep=',', index=False)
    display(df.head(10))
def Spatial_vars(scenario,var):
    name = {'hist':'SSP245','ssp245':'SSP245','ssp585':'SSP585'}[scenario]
    period = {'hist':'hist','ssp245':'futu','ssp585':'futu'}[scenario]
    data = pd.read_csv(PATH + f'\\2_Chapter2_Tables\\3_Drought\\{name}\\{var}.csv',header=0)
    df = data[['Station','Lon','Lat','Region']].copy()
    for col in ['ed','md','norm','drought','no','mean']:
        df[col] = data[f'{period}_{col}']
    geometry = [Point(xy) for xy in zip(df['Lon'], df['Lat'])]
    gdf = gpd.GeoDataFrame(df, geometry=geometry, crs="EPSG:4326")
    creat_file(PATH + f'\\Figures\\Fig.S Spatial_map\\Plot_spatial_vars')
    gdf.to_file(PATH + f'\\Figures\\Fig.S Spatial_map\\Plot_spatial_vars\\{scenario}_{var}.shp', driver='ESRI Shapefile', encoding='utf-8')
    print(f'finished_{scenario}_{var}')
def Spatial_Soil(var):
    name = {'SOC':'SOC(%)','AN':'AN(ppm)','CN':'CN','pH':'pH',
            'Sand':'Sand(%)','Silt':'Silt(%)','Clay':'Clay(%)','BD':'BD(g/cm3)',
            'LL':'LL(mm/mm)','DUL':'DUL(mm/mm)','SAT':'SAT(mm/mm)','KS':'KS(mm/day)'}[var]
    df = pd.read_csv(f'D:\\APSIM_Database_0.1deg\\0.Samples\\Soil_Tiffs\\Sum_1m.csv',header=0)
    bg = gpd.read_file(PATH+f'\\0_Database\\Database.gdb', layer='BG')
    geometry = [Point(xy) for xy in zip(df['Lon'], df['Lat'])]
    points_gdf = gpd.GeoDataFrame(df, geometry=geometry, crs="EPSG:4326")
    mask = points_gdf.within(bg.union_all())
    df = df[mask].copy()

    res = 0.1
    lon_min, lon_max = df['Lon'].min(), df['Lon'].max()
    lat_min, lat_max = df['Lat'].min(), df['Lat'].max()
    cols = int(round((lon_max - lon_min) / res)) + 1
    rows = int(round((lat_max - lat_min) / res)) + 1
    transform = from_origin(lon_min - res / 2, lat_max + res / 2, res, res)
    row_indices = np.round((lat_max - df['Lat'].values) / res).astype(int)
    col_indices = np.round((df['Lon'].values - lon_min) / res).astype(int)
    dtype = 'float32'
    nodata_val =  np.nan
    grid_data = np.full((rows, cols), nodata_val, dtype=dtype)
    grid_data[row_indices, col_indices] = df[name].values
    creat_file(PATH+f'\\Figures\\Fig.S Spatial_map\\Plot_spatial_soil')
    with rasterio.open(PATH+f'\\Figures\\Fig.S Spatial_map\\Plot_spatial_soil\\{var}.tif',
                       'w',
                       driver='GTiff',
                       height=rows,
                       width=cols,
                       count=1,
                       dtype='float32',
                       crs='EPSG:4326',
                       transform=transform,
                       nodata=nodata_val) as new_dataset:
        new_dataset.write(grid_data, 1)
    print(f'finished_{var}')
def Spatial_Soil_texture():
    '''
    Texture             Texture_Code
    Silty clay          12
    Clay                13
    Loam                21
    Clay loam           22
    Silty clay loam     23
    Sandy loam          31
    Loamy sand          32
    Sand                33
    Sandy clay loam     34
    '''
    df = pd.read_csv(f'D:\\APSIM_Database_0.1deg\\0.Samples\\Soil_Tiffs\\Sum_1m.csv',header=0)
    bg = gpd.read_file(PATH+f'\\0_Database\\Database.gdb', layer='BG')
    geometry = [Point(xy) for xy in zip(df['Lon'], df['Lat'])]
    points_gdf = gpd.GeoDataFrame(df, geometry=geometry, crs="EPSG:4326")
    mask = points_gdf.within(bg.union_all())
    df = df[mask].copy()
    print(df.head(10))
    res = 0.1
    lon_min, lon_max = df['Lon'].min(), df['Lon'].max()
    lat_min, lat_max = df['Lat'].min(), df['Lat'].max()
    cols = int(round((lon_max - lon_min) / res)) + 1
    rows = int(round((lat_max - lat_min) / res)) + 1
    transform = from_origin(lon_min - res / 2, lat_max + res / 2, res, res)
    row_indices = np.round((lat_max - df['Lat'].values) / res).astype(int)
    col_indices = np.round((df['Lon'].values - lon_min) / res).astype(int)
    dtype = 'float32'
    nodata_val =  np.nan
    grid_data = np.full((rows, cols), nodata_val, dtype=dtype)
    grid_data[row_indices, col_indices] = df['Texture_Code'].values
    with rasterio.open(PATH+f'\\Figures\\Fig.S Spatial_map\\Plot_spatial_soil\\Texture.tif',
                       'w',
                       driver='GTiff',
                       height=rows,
                       width=cols,
                       count=1,
                       dtype='float32',
                       crs='EPSG:4326',
                       transform=transform,
                       nodata=nodata_val) as new_dataset:
        new_dataset.write(grid_data, 1)
    print(f'finished_Texture')
def Base_information():
    df = pd.read_csv(PATH + f'\\2_Chapter2_Database\\Base_information.csv',header=0)
    stations = STATIONS()
    df = df[df['Station'].isin(stations)]
    display(df.head(10))
    geometry = [Point(xy) for xy in zip(df['Lon'], df['Lat'])]
    gdf = gpd.GeoDataFrame(df, geometry=geometry, crs="EPSG:4326")
    creat_file(PATH + f'\\Figures\\Fig.S Spatial_map\\Plot_spatial_vars')
    gdf.to_file(PATH + f'\\Figures\\Fig.S Spatial_map\\Plot_spatial_vars\\Base_information.shp', driver='ESRI Shapefile', encoding='utf-8')


# ++++++++++++ Spatial Maps for Fig.5 ++++++++++++
if __name__ == '__main__':
    Spatial_SWI_SNI()


# ++++++++++++ Spatial Maps for climate & yield ++++++++++++
if __name__ == '__main__':
    Base_information()
if __name__ == '__main__':
    cols = ['yield','maxt','mint','radn','rain']
    for scenario in ['hist', 'ssp245', 'ssp585']:
        for v in cols:
            Spatial_vars(scenario,v)


# ++++++++++++ Spatial Maps soil ++++++++++++
if __name__ == '__main__':
    soilvars = ['SOC','AN','CN','pH','Sand','Silt','Clay','BD','LL','DUL','SAT','KS']
    for v in soilvars:
        Spatial_Soil(v)
if __name__ == '__main__':
    Spatial_Soil_texture()