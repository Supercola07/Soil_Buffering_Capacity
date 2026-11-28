#%%
import os
import math
import numpy as np
import pandas as pd
import seaborn as sns
from scipy import stats
from Global_variables import PATH
from matplotlib import pyplot as plt
from sklearn.metrics import mean_squared_error
from matplotlib.colors import LinearSegmentedColormap
plt.rcParams['font.family'] = 'Times New Roman'



def R2(y,y_pred):
    ss_res = np.sum((y - y_pred) ** 2)
    ss_tot = np.sum((y - np.mean(y)) ** 2)
    r2 = 1 - (ss_res / ss_tot)
    return r2
def nRMSE(o,s):
    n = o.shape[0]
    Pi_Oi = s - o
    sumPi_Oi2 = np.sum(Pi_Oi ** 2)
    result = (100 / np.mean(o)) * ((sumPi_Oi2/n)**0.5)
    return str(result)[0:4]
def RMSE(o,s):
    mse = mean_squared_error(o,s)
    result = math.sqrt(mse)
    return str(result)[0:4]
def Liner(obs, sim):
    linear = stats.linregress(obs, sim)
    head = linear.slope * obs + linear.intercept
    ssr = np.sum((head - obs) ** 2)
    obs_mean = np.mean(obs)
    sst = np.sum((obs - obs_mean) ** 2)
    return linear.slope, linear.intercept, linear.pvalue
def subpic():
    def set_aspect(w, x=6.69, y=4):
        h = (x * w) / y
        return h
    fig = plt.figure(figsize=[6.69,4.2], dpi=500)
    left = 0.05
    bottom = 0.06
    w = 0.165
    h = set_aspect(w, x=6.69, y=4)
    sw = 0.025
    sh = 0.03
    ax1 = plt.axes([left,         bottom+2*(h+sh),w,h],fc='whitesmoke')
    ax2 = plt.axes([left+1*(w+sw),bottom+2*(h+sh),w,h],fc='whitesmoke')
    ax3 = plt.axes([left+2*(w+sw),bottom+2*(h+sh),w,h],fc='whitesmoke')
    ax4 = plt.axes([left+3*(w+sw),bottom+2*(h+sh),w,h],fc='whitesmoke')
    ax5 = plt.axes([left+4*(w+sw),bottom+2*(h+sh),w,h],fc='whitesmoke')
    bx1 = plt.axes([left,         bottom+1*(h+sh),w,h],fc='whitesmoke')
    bx2 = plt.axes([left+1*(w+sw),bottom+1*(h+sh),w,h],fc='whitesmoke')
    bx3 = plt.axes([left+2*(w+sw),bottom+1*(h+sh),w,h],fc='whitesmoke')
    bx4 = plt.axes([left+3*(w+sw),bottom+1*(h+sh),w,h],fc='whitesmoke')
    bx5 = plt.axes([left+4*(w+sw),bottom+1*(h+sh),w,h],fc='whitesmoke')
    cx1 = plt.axes([left,         bottom,w,h],fc='whitesmoke')
    cx2 = plt.axes([left+1*(w+sw),bottom,w,h],fc='whitesmoke')
    cx3 = plt.axes([left+2*(w+sw),bottom,w,h],fc='whitesmoke')
    cx4 = plt.axes([left+3*(w+sw),bottom,w,h],fc='whitesmoke')
    cx5 = plt.axes([left+4*(w+sw),bottom,w,h],fc='whitesmoke')
    for i in range(5):
        text1 = ['a','b','c','d','e'][i]
        text2 = ['f','g','h','i','j'][i]
        text3 = ['k','l','m','n','o'][i]
        eval(f'ax{i+1}').text(0.1,0.92,text1,size=10,fontweight='bold',ha='center',va='center',rotation=0,transform=eval(f'ax{i+1}').transAxes)
        eval(f'bx{i+1}').text(0.1,0.92,text2,size=10,fontweight='bold',ha='center',va='center',rotation=0,transform=eval(f'bx{i+1}').transAxes)
        eval(f'cx{i+1}').text(0.1,0.92,text3,size=10,fontweight='bold',ha='center',va='center',rotation=0,transform=eval(f'cx{i+1}').transAxes)
    return ax1,ax2,ax3,ax4,ax5,bx1,bx2,bx3,bx4,bx5,cx1,cx2,cx3,cx4,cx5
def Plot_Validation(region,period,ax):
    def line_plot(ax,xmin,xmax,a,b,color,lw,style):
        x_values = np.linspace(xmin,xmax, 100) 
        y_values = a * x_values + b
        ax.plot(x_values, y_values, color=color, linestyle=style, linewidth=lw,zorder=10)

    df = pd.read_csv(PATH + f'\\5_Chapter5_Verification\\1_APSIM_RF\\2_Tables\\RF_APSIM_Loss.csv', header=0)
    df = df[df['Region']==region].copy()
    target = 'drt'
    if period=='hist':
        df = df[df['SSP']==585].copy()
        df.dropna(inplace=True)
        rf_pred = df[f'RF_hist_{target}'].values
        apsim_pred = df[f'APSIM_hist_{target}'].values
    elif period=='ssp245':
        df = df[df['SSP']==245].copy()
        df.dropna(inplace=True)
        rf_pred = df[f'RF_futu_{target}'].values
        apsim_pred = df[f'APSIM_futu_{target}'].values
    elif period=='ssp585':
        df = df[df['SSP']==585].copy()
        df.dropna(inplace=True)
        rf_pred = df[f'RF_futu_{target}'].values
        apsim_pred = df[f'APSIM_futu_{target}'].values
    else:pass
    colors = [(0.0, '#002673'),
              (0.1, '#9CBBFF'),
              (0.2, '#9CD6FF'),
              (0.3, '#6CCE59'),
              (0.4, '#EFFFAD'),
              (0.5, '#FFD599'),
              (0.6, '#FD8D3C'),
              (1.0, '#543005')]
    cmap = LinearSegmentedColormap.from_list("custom_cmap", colors)
    sns.kdeplot(x=rf_pred,
                y=apsim_pred,
                cmap=cmap, 
                fill=True,
                thresh=0.08,
                levels=100,
                ax=ax)
    a, b, p = Liner(rf_pred, apsim_pred)
    size = 6
    r2 = R2(rf_pred, apsim_pred)
    ax.text(0.99,0.15, r'$\mathregular{R^{2}}$'+f' = {round(r2, 2)}', size=size, ha='right', va='center', rotation=0, transform=ax.transAxes)
    ax.text(0.99,0.05, f'y = {round(a,2)}x + {round(b,2)} (p<0.05)', size=size, ha='right', va='center', rotation=0, transform=ax.transAxes)
    lim = {1:[-3,1],2:[-3.2,0.4],3:[-4.5,0.7],4:[-4,1.3],5:[-4.3,1]}[region]
    ax.set_xlim([lim[0],lim[-1]])
    ax.set_ylim([lim[0],lim[-1]])
    line_plot(ax,lim[0],lim[-1],a,b,'red',  1,'--')
    line_plot(ax,lim[0],lim[-1],1,0,'black', 0.5,'-')
    tick = {1:[-3,-2,-1,0],2:[-3,-2,-1,0],3:[-4,-3,-2,-1,0],4:[-4,-3,-2,-1,0],5:[-4,-3,-2,-1,0]}[region]
    ax.set_xticks(tick)
    ax.set_yticks(tick)
    ax.set_xticklabels(labels=tick, size=size, rotation=0)
    ax.set_yticklabels(labels=tick, size=size, rotation=0)
    ax.tick_params(axis='x', length=2, width=1, pad=1, direction='out')
    ax.tick_params(axis='y', length=2, width=1, pad=1, direction='out')
    if period=='hist':
        ax.text(0.5, 1.07,['NEC','NWC','NCP','SWC','SEC'][region-1], size=9, va='center', ha='center', rotation=0,transform=ax.transAxes)
    if period=='ssp585':
        ax.text(0.5, -0.14,'RF-predicted yield loss '+r'(t $\mathregular{ha^{-1}}$)', size=size, va='center', ha='center', rotation=0,transform=ax.transAxes)
    if region==1:
        ax.text(-0.13,0.5, 'APSIM-simulated yield loss '+r'(t $\mathregular{ha^{-1}}$)', size=size, va='center', ha='right', rotation=90,transform=ax.transAxes)



# +++++++++++ APSIM VS RF +++++++++++
if __name__ == '__main__':
    ax1,ax2,ax3,ax4,ax5,bx1,bx2,bx3,bx4,bx5,cx1,cx2,cx3,cx4,cx5 = subpic()
    for region in [1,2,3,4,5]:
        Plot_Validation(region,'hist',  eval(f'ax{region}'))
        Plot_Validation(region,'ssp245',eval(f'bx{region}'))
        Plot_Validation(region,'ssp585',eval(f'cx{region}'))
    plt.savefig(PATH + '\\Figures\\Fig.S_APSIM_RF.jpg', dpi=400)
    os.startfile(PATH + '\\Figures\\Fig.S_APSIM_RF.jpg')
    plt.close('all')
