#%%
import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from Global_variables import PATH
from IPython.display import display
from scipy.stats import gaussian_kde
from Global_variables import creat_file
plt.rcParams['font.family'] = 'Times New Roman'
plt.rcParams['font.size'] = 6


def subpic(width,height):
    fig = plt.figure(figsize=[width,height], dpi=500)
    left = 0.12
    down = 0.16
    w1 = 0.465
    w2 = 0.36
    sw = 0.05
    h = 0.8
    ax1 = plt.axes([left,       down, w1, h])
    ax2 = plt.axes([left+w1+sw, down, w2, h])
    return ax1,ax2,fig
def Plot_time(region,ax):
    def ylim(region):
        lim, ticks = [], []
        if region == 1:
            lim = [6.5,9.7]
            ticks = [7,7.5,8,8.5,9,9.5]
        elif region == 2:
            lim = [3.9,7.1]
            ticks = [4,4.5,5,5.5,6,6.5,7]
        elif region == 3:
            lim = [5.3,9.2]
            ticks = [5.5,6,6.5,7,7.5,8,8.5,9]
        elif region == 4:
            lim = [6.4,8.5]
            ticks = [6.5,7,7.5,8,8.5]
        elif region == 5:
            lim = [4.5,7.1]
            ticks = [5,5.5,6,6.5,7]
        else:
            pass
        return lim, ticks

    for t in [0,1]:
        ssp = [245,585][t]
        data = pd.read_csv(PATH + f'\\2_Chapter2_Tables\\4_Time\\SSP{ssp}\\Region{region}_yield.csv',header=0)
        data.index = data['year'].values
        x = data['year'].values
        y0 =      data['mean'].values/1000
        y =       data['sliding_mean'].values/1000
        y_lower = data['sliding_c3_lower'].values/1000
        y_upper = data['sliding_c3_upper'].values/1000
        c1 = ['#3DA199','#FBD385'][t]
        c2 = ['#DBEFED','#FDF1CE'][t]
        ax.fill_between(x, y_lower, y_upper, color=c2,edgecolor='none',alpha=0.6)
        ax.plot(x, y0, '-', color=c1, linewidth=0.1)
        ax.plot(x, y, '-', color=c1, linewidth=0.8)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.spines['left'].set_linewidth(0.5)
    ax.spines['bottom'].set_linewidth(0.5)
    ax.tick_params(axis='x', which='both', bottom=True, labelbottom=True, top=False, labeltop=False)
    ax.tick_params(axis='y', which='both', left=True, labelleft=True, right=False, labelright=False)
    ax.tick_params(axis='x', length=2, width=0.5, pad=-1, direction='out')
    ax.tick_params(axis='y', length=2, width=0.5, pad=1, direction='out')
    ax.set_xlim([1975,2066])
    ax.set_xticks([1975,1995,2014,2026,2045,2065])
    ax.set_xticklabels(labels=[1975,1995,2014,2026,2045,2065],rotation=45)
    lim, ticks = ylim(region)
    ax.set_ylim(lim)
    ax.set_yticks(ticks)
    ax.spines['bottom'].set_bounds(1975,2065)
    ax.spines['left'].set_bounds(ticks[0], ticks[-1])
    ax.text(-0.14, 0.5, r'Maize yield (t $\mathregular{ha^{-1}}$)', size=6, ha='right', va='center', rotation=90,transform=ax.transAxes)
def Plot_yield_loss(region,ax):
    def density_plot(dy,ny,x0,ax):
        dy = dy[~np.isnan(dy)]
        ny = ny[~np.isnan(ny)]
        height = 0.8
        bw_method = 0.1
        y = np.linspace(np.min(dy), np.max(dy), 300)
        density = gaussian_kde(dy,bw_method=bw_method)
        x = density(y)
        x = (x - np.min(x)) / (np.max(x) - np.min(x)) * height
        ax.fill_betweenx(y,x0,x0+x,color='#FFBB7C',alpha=0.3,edgecolor='none')
        ax.plot([x0,x0+height],[np.mean(dy),np.mean(dy)],  color='#FD8D3C', linewidth=0.8)
        delta = (np.mean(dy)-np.mean(ny))/np.mean(ny)*100
        text = f'{round(np.mean(dy),1)}\n({np.round(delta,1)}%)'
        ax.text(x0,np.mean(dy)-0.1, text,ha='left',va='top',color='#FD8D3C',fontweight='bold',size=5,zorder=5)
        y = np.linspace(np.min(ny), np.max(ny), 300)
        density = gaussian_kde(ny,bw_method=bw_method)
        x = density(y)
        x = (x - np.min(x)) / (np.max(x) - np.min(x)) * height
        ax.fill_betweenx(y,x0,x0+x,color='#C7D3E9',alpha=0.3,edgecolor='none')
        ax.plot([x0,x0+height],[np.mean(ny),np.mean(ny)],  color='#3288BD', linewidth=0.8)
        ax.text(x0,np.mean(ny)+0.1, round(np.mean(ny),1),ha='left',va='bottom',color='#3288BD',fontweight='bold',size=6)
    def ylim(region):
        lim, ticks = [], []
        if region == 1:
            lim = [4.5,11.5]
            ticks = [5,6,7,8,9,10,11]
        elif region == 2:
            lim = [1,11]
            ticks = [2,3,4,5,6,7,8,9,10]
        elif region == 3:
            lim = [1,12]
            ticks = [2,3,4,5,6,7,8,9,10,11]
        elif region == 4:
            lim = [2.7,11.3]
            ticks = [4,5,6,7,8,9,10,11]
        elif region == 5:
            lim = [1.5,9.5]
            ticks = [2,3,4,5,6,7,8,9]
        else:
            pass
        return lim, ticks

    yield_loss = {'Region':region}
    t1,t2 = 'drought','no'
    for position in [1,2]:
        scenario = ['hist','futu'][position-1]
        df = pd.read_csv(PATH+f'\\2_Chapter2_Tables\\3_Drought\\SSP245\\yield.csv',header=0)
        df = df[df['Region']==region]
        l = {}
        for v in ['ed','md','norm','drought','no']:
            l[v] = df[f'{scenario}_{v}'].values / 1000
        density_plot(l[t1],l[t2], position, ax)
        delta = np.nanmean(l[t2]) - np.nanmean(l[t1])
        print(f'SSP245 Region{region} {scenario} {delta:.3f}')
        yield_loss[scenario] = np.round(delta,3)
    for position in [3]:
        scenario = ['futu'][position-3]
        df = pd.read_csv(PATH+f'\\2_Chapter2_Tables\\3_Drought\\SSP585\\yield.csv',header=0)
        df = df[df['Region']==region]
        l = {}
        for v in ['ed', 'md', 'norm', 'drought', 'no']:
            l[v] = df[f'{scenario}_{v}'].values / 1000
        density_plot(l[t1],l[t2], position, ax)
        delta = np.nanmean(l[t2]) - np.nanmean(l[t1])
        print(f'SSP585 Region{region} {scenario} {delta:.3f}')
        yield_loss[scenario] = np.round(delta,3)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.spines['left'].set_linewidth(0.5)
    ax.spines['bottom'].set_linewidth(0.5)
    ax.tick_params(axis='x', which='both', bottom=True, labelbottom=False, top=False, labeltop=False)
    ax.tick_params(axis='y', which='both', left=True, labelleft=True, right=False, labelright=False)
    ax.tick_params(axis='x', length=0, width=0.5, pad=-2, direction='out')
    ax.tick_params(axis='y', length=2, width=0.5, pad=1, direction='out')
    ax.spines['bottom'].set_visible(False)
    lim, ticks = ylim(region)
    ax.set_ylim(lim)
    ax.set_yticks(ticks)
    ax.spines['left'].set_bounds(ticks[0], ticks[-1])
def Region_SBC(ssp):
    data = pd.read_csv(PATH+f'\\2_Chapter2_Tables\\3_Drought\\SSP{ssp}\\yield.csv',header=0)
    df1 = pd.DataFrame(index=[1,2,3,4,5,'all'],columns=['ed_loss_hist','ed_loss_futu','md_loss_hist','md_loss_futu','drt_loss_hist','drt_loss_futu'])
    df2 = df1.copy()
    target = 'no'
    for region in [1,2,3,4,5,'all']:
        if region == 'all':
            d = data.copy()
        else:
            d = data[data['Region']==region].copy()
        df1.loc[region,'ed_loss_hist'] = np.nanmean(d[f'hist_{target}']-d[f'hist_ed'])/1000
        df1.loc[region,'md_loss_hist'] = np.nanmean(d[f'hist_{target}']-d[f'hist_md'])/1000
        df1.loc[region,'drt_loss_hist'] = np.nanmean(d[f'hist_{target}']-d[f'hist_drought'])/1000
        df1.loc[region,'ed_loss_futu'] = np.nanmean(d[f'futu_{target}']-d[f'futu_ed'])/1000
        df1.loc[region,'md_loss_futu'] = np.nanmean(d[f'futu_{target}']-d[f'futu_md'])/1000
        df1.loc[region,'drt_loss_futu'] = np.nanmean(d[f'futu_{target}']-d[f'futu_drought'])/1000
        df2.loc[region,'ed_loss_hist'] = np.nanstd(d[f'hist_{target}']-d[f'hist_ed'])/1000
        df2.loc[region,'md_loss_hist'] = np.nanstd(d[f'hist_{target}']-d[f'hist_md'])/1000
        df2.loc[region,'drt_loss_hist'] = np.nanstd(d[f'hist_{target}']-d[f'hist_drought'])/1000
        df2.loc[region,'ed_loss_futu'] = np.nanstd(d[f'futu_{target}']-d[f'futu_ed'])/1000
        df2.loc[region,'md_loss_futu'] = np.nanstd(d[f'futu_{target}']-d[f'futu_md'])/1000
        df2.loc[region,'drt_loss_futu'] = np.nanstd(d[f'futu_{target}']-d[f'futu_drought'])/1000
    display(df1)



# ++++++++++++ Fig.3 ++++++++++++
if __name__ == '__main__':
    for region in [1,2,3,4,5]:
        ax1,ax2,fig = subpic(2.22,1.5)
        Plot_time(region, ax1)
        Plot_yield_loss(region, ax2)
        creat_file(PATH + f'\\Figures\\Fig.3')
        plt.savefig(PATH + f'\\Figures\\Fig.3\\Region{region}.jpg', dpi=600)
        os.startfile(PATH + f'\\Figures\\Fig.3\\Region{region}.jpg')
        plt.close('all')

# ++++++++++++ Regional mean ++++++++++++
if __name__ == '__main__':
    Region_SBC(245)
    Region_SBC(585)