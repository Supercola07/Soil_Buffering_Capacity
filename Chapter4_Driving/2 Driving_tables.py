#%%
import numpy as np
import pandas as pd
import statsmodels.api as sm
from Global_variables import PATH
from Global_variables import creat_file


regions = [1,2,3,4,5]
droughts = ['ed','md']
periods = ['hist','futu_ssp245','futu_ssp585']
focus = ['SOC','AN','CN','pH','BD','LL','DUL','KS','Clay','Sand']
B = 300

def Part1():
    def Coef(y,X):
        X = np.column_stack([np.ones(len(y)),X])
        return np.linalg.lstsq(X,y,rcond=None)[0]
    def One_group(region,drought):
        df = pd.read_csv(PATH + f'\\4_Chapter4_Driving\\1_PCA\\Region{region}.csv',header=0)
        load = pd.read_csv(PATH + f'\\4_Chapter4_Driving\\1_PCA\\Region{region}_loading.csv',header=0).set_index('Var')
        cols = {'hist':f'SSP245_hist_{drought}','futu_ssp245':f'SSP245_futu_{drought}','futu_ssp585':f'SSP585_futu_{drought}'}
        data = pd.DataFrame({'SWI':df['SWI'],'SNI':df['SNI']},index=df.index)
        for period in periods:
            data[period] = df[cols[period]]
        data = data.dropna()
        top = lambda c: '+'.join(load[c].abs().sort_values(ascending=False).index[:3])
        out = []
        for period in periods:
            fit = sm.OLS(data[period],sm.add_constant(data[['SWI','SNI']])).fit()
            fit1 = sm.OLS(data[period],sm.add_constant(data[['SWI']])).fit()
            fit2 = sm.OLS(data[period],sm.add_constant(data[['SNI']])).fit()
            r2 = fit.rsquared
            r21 = fit1.rsquared
            r22 = fit2.rsquared
            ci = fit.conf_int()
            out.append({'Region':region,'Drought':drought,'Period':period,'n':len(data),
                        'SWI':fit.params['SWI'],'SWI_se':fit.bse['SWI'],'SWI_p':fit.pvalues['SWI'],
                        'SWI_lo':ci.loc['SWI',0],'SWI_hi':ci.loc['SWI',1],
                        'SNI':fit.params['SNI'],'SNI_se':fit.bse['SNI'],'SNI_p':fit.pvalues['SNI'],
                        'SNI_lo':ci.loc['SNI',0],'SNI_hi':ci.loc['SNI',1],
                        'corr':data['SWI'].corr(data['SNI']),
                        'R2':r2,'R2_SWI':r21,'R2_SNI':r22,
                        'Var_SWI':load['PCA1_explain'].iloc[0],'Var_SNI':load['PCA2_explain'].iloc[0],
                        'SWI_top':top('SWI'),'SNI_top':top('SNI')})
        rng = np.random.default_rng(23)
        ds = []
        for _ in range(B):
            d = data.iloc[rng.integers(0,len(data),len(data))]
            c = {}
            for period in periods:
                c[period] = Coef(d[period].values,d[['SWI','SNI']].values)[1:]
            ds.append([c['futu_ssp245'][0]-c['hist'][0],c['futu_ssp585'][0]-c['hist'][0],
                       c['futu_ssp245'][1]-c['hist'][1],c['futu_ssp585'][1]-c['hist'][1]])
        ds = np.array(ds)
        b = {row['Period']:row for row in out}
        delta = []
        for ssp,j in [(245,0),(585,1)]:
            name = f'futu_ssp{ssp}'
            delta.append({'Region':region,'Drought':drought,'Scenario':ssp,
                          'dSWI':b[name]['SWI']-b['hist']['SWI'],
                          'dSWI_lo':np.percentile(ds[:,j],2.5),'dSWI_hi':np.percentile(ds[:,j],97.5),
                          'dSNI':b[name]['SNI']-b['hist']['SNI'],
                          'dSNI_lo':np.percentile(ds[:,2+j],2.5),'dSNI_hi':np.percentile(ds[:,2+j],97.5)})
        return pd.DataFrame(out),pd.DataFrame(delta)

    P1 = []
    P1d = []
    for region in regions:
        for drought in droughts:
            p1,p1d = One_group(region,drought)
            P1.append(p1)
            P1d.append(p1d)
            print(f'finished Region{region} {drought}')
    df = pd.concat(P1,ignore_index=True)
    df_delta = pd.concat(P1d,ignore_index=True)
    df.to_csv(PATH + '\\4_Chapter4_Driving\\2_Driving\\Part1.csv',header=True,sep=',',index=False)
    df_delta.to_csv(PATH + '\\4_Chapter4_Driving\\2_Driving\\Part1_delta.csv',header=True,sep=',',index=False)

def Part2():
    def Coef(y,X):
        X = np.column_stack([np.ones(len(y)),X])
        return np.linalg.lstsq(X,y,rcond=None)[0]
    def One_group(region,drought):
        df = pd.read_csv(PATH + f'\\4_Chapter4_Driving\\1_PCA\\Region{region}.csv',header=0)
        load = pd.read_csv(PATH + f'\\4_Chapter4_Driving\\1_PCA\\Region{region}_loading.csv',header=0).set_index('Var')
        cols = {'hist':f'SSP245_hist_{drought}','futu_ssp245':f'SSP245_futu_{drought}','futu_ssp585':f'SSP585_futu_{drought}'}
        data = pd.DataFrame({'SWI':df['SWI'],'SNI':df['SNI']},index=df.index)
        for period in periods:
            data[period] = df[cols[period]]
        data = data.dropna()
        b = {}
        for period in periods:
            fit = sm.OLS(data[period],sm.add_constant(data[['SWI','SNI']])).fit()
            b[period] = [fit.params['SWI'],fit.params['SNI']]
        rng = np.random.default_rng(23)
        bs = []
        P = data[['SWI','SNI']].values
        Y = {period:data[period].values for period in periods}
        for _ in range(B):
            idx = rng.integers(0,len(data),len(data))
            row = []
            for period in periods:
                row += list(Coef(Y[period][idx],P[idx])[1:])
            bs.append(row)
        bs = np.array(bs)
        rows = []
        d_rows = []
        for X in focus:
            Ls = load.loc[X,'SWI']
            Ln = load.loc[X,'SNI']
            cv = {}
            cp = {}
            for p,period in enumerate(periods):
                cv[period] = Ls*b[period][0]+Ln*b[period][1]
                cp[period] = Ls*bs[:,2*p]+Ln*bs[:,2*p+1]
            lo = {period:np.percentile(cp[period],2.5) for period in periods}
            hi = {period:np.percentile(cp[period],97.5) for period in periods}
            for period in periods:
                rows.append({'Region':region,'Drought':drought,'Period':period,
                             'Indicator':X,'Loading_SWI':Ls,'Loading_SNI':Ln,'n':len(data),
                             'Contrib':cv[period],'Contrib_lo':lo[period],'Contrib_hi':hi[period]})
            for ssp in [245,585]:
                name = f'futu_ssp{ssp}'
                d = cp[name]-cp['hist']
                lo_d = np.percentile(d,2.5)
                hi_d = np.percentile(d,97.5)
                stable = (lo['hist']>0 and lo[name]>0) or (hi['hist']<0 and hi[name]<0)
                changed = lo_d>0 or hi_d<0
                d_rows.append({'Region':region,'Drought':drought,'Scenario':ssp,'Indicator':X,
                               'Delta':cv[name]-cv['hist'],'Delta_lo':lo_d,'Delta_hi':hi_d,
                               'Stable':stable,'Changed':changed})
        return pd.DataFrame(rows),pd.DataFrame(d_rows)

    P2 = []
    P2d = []
    for region in regions:
        for drought in droughts:
            p2,p2d = One_group(region,drought)
            P2.append(p2)
            P2d.append(p2d)
            print(f'finished Region{region} {drought}')
    df = pd.concat(P2,ignore_index=True)
    df_delta = pd.concat(P2d,ignore_index=True)
    df.to_csv(PATH + '\\4_Chapter4_Driving\\2_Driving\\Part2.csv',header=True,sep=',',index=False)
    df_delta.to_csv(PATH + '\\4_Chapter4_Driving\\2_Driving\\Part2_delta.csv',header=True,sep=',',index=False)



# ++++++++++++ Part1 + Part2 ++++++++++++
if __name__ == '__main__':
    creat_file(PATH + '\\4_Chapter4_Driving\\2_Driving')
    Part1()
    Part2()
