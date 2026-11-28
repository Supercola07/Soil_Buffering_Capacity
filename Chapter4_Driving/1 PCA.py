#%%
import pandas as pd
from Global_variables import PATH
from sklearn.decomposition import PCA
from Global_variables import creat_file

def PCA_Table(region):
    def Calculation(df):
        X = df[allvars]
        p = PCA(2).fit(X)
        S = p.transform(X)
        sd = S.std(0)
        S = (S - S.mean(0)) / sd
        data = pd.DataFrame(S)
        data.columns = ['PCA1','PCA2']
        loadings = pd.DataFrame(p.components_/sd[:,None], index=['PCA1','PCA2'], columns=allvars).T
        explain = p.explained_variance_ratio_
        loadings['PCA1_explain'] = explain[0]
        loadings['PCA2_explain'] = explain[1]
        cols = ['Soil','Sort','box','SSP245_hist_ed','SSP245_hist_md','SSP245_hist_drt','SSP245_futu_ed','SSP245_futu_md','SSP245_futu_drt','SSP585_hist_ed',
                 'SSP585_hist_md','SSP585_hist_drt','SSP585_futu_ed','SSP585_futu_md','SSP585_futu_drt']
        df = df[cols+allvars]
        df = pd.concat((df,data),axis=1)
        return df,loadings

    allvars = ['SOC','AN','CN','pH','BD','LL','DUL','KS','Clay','Sand']
    df = pd.read_csv(PATH + f'\\3_Chapter3_Soil_buffer\\4_Soil_buffer\\ALL\\Region{region}.csv',header=0)
    for c in allvars:
        df[c] = (df[c]-df[c].mean())/df[c].std()
    df,loadings = Calculation(df)
    df = df.rename(columns={'PCA1':'SWI','PCA2':'SNI'})
    loadings = loadings.rename(columns={'PCA1':'SWI','PCA2':'SNI'})
    loadings.reset_index(inplace=True)
    loadings = loadings.rename(columns={'index':'Var'})
    df.to_csv(PATH + f'\\4_Chapter4_Driving\\1_PCA\\Region{region}.csv',header=True, sep=',', index=False)
    loadings.to_csv(PATH + f'\\4_Chapter4_Driving\\1_PCA\\Region{region}_loading.csv',header=True, sep=',', index=False)
 


# ++++++++++++ PCA ++++++++++++
if __name__ == '__main__':
    creat_file(PATH + '\\4_Chapter4_Driving\\1_PCA')
    for region in [1,2,3,4,5]:
        PCA_Table(region)
