#%%
import os
import pandas as pd
import matplotlib.pyplot as plt
from Global_variables import PATH
plt.rcParams['font.family'] = 'Times New Roman'
plt.rcParams['font.size'] = 6


def subpic():
    fig = plt.figure(figsize=[6.69,4], dpi=500)
    left = 0.08
    bottom = 0.08
    w = 0.295
    h = 0.42
    sw = 0.01
    sh = 0.03
    ax1 = plt.axes([left,         bottom+1*(h+sh),w,h])
    ax2 = plt.axes([left+1*(w+sw),bottom+1*(h+sh),w,h])
    ax3 = plt.axes([left+2*(w+sw),bottom+1*(h+sh),w,h])
    bx1 = plt.axes([left,         bottom,w,h])
    bx2 = plt.axes([left+1*(w+sw),bottom,w,h])
    bx3 = plt.axes([left+2*(w+sw),bottom,w,h])
    for i in range(3):
        text1 = ['a','b','c'][i]
        text2 = ['d','e','f'][i]
        eval(f'ax{i+1}').text(0.9,0.92,text1,size=15,fontweight='bold',ha='center',va='center',rotation=0,transform=eval(f'ax{i+1}').transAxes)
        eval(f'bx{i+1}').text(0.9,0.92,text2,size=15,fontweight='bold',ha='center',va='center',rotation=0,transform=eval(f'bx{i+1}').transAxes)
    return ax1,ax2,ax3,bx1,bx2,bx3
def Plot(drought,period,ax):
    def Point_range(ax,y0,base,min,q5,mean,q95,max):
        color = 'red'
        ms = 7
        width = 0.3
        lc_e = 'black'
        lw_e = 0.8
        ax.plot((mean,mean),(y0,y0),'o',ms=ms,color=color,zorder=3)
        ax.plot((q5,mean),(y0,y0),'-',linewidth=lw_e,color=lc_e,zorder=2)
        ax.plot((mean,q95),(y0,y0),'-',linewidth=lw_e,color=lc_e,zorder=2)
        ax.plot((q5,q5),(y0-0.5*width,y0+0.5*width),'-',linewidth=lw_e,color=lc_e,zorder=2)
        ax.plot((q95,q95),(y0-0.5*width,y0+0.5*width),'-',linewidth=lw_e,color=lc_e,zorder=2)
        base_width = 0.6
        base_color = 'lightgray'
        ax.barh(y0, width=base,height=base_width, left=0, color=base_color, edgecolor=None, linewidth=0)
    
    df = pd.read_csv(PATH + f"\\5_Chapter5_Verification\\2_Uncertainty\\SBC_Uncertainty.csv", header=0)
    for region in [1,2,3,4,5]:
        mean = df[(df.Region==region)&(df.Drought==drought)&(df.Stage==period)]['SBC_mean'].values[0]
        q5 = df[(df.Region==region)&(df.Drought==drought)&(df.Stage==period)]['SBC_p5'].values[0]
        q95 = df[(df.Region==region)&(df.Drought==drought)&(df.Stage==period)]['SBC_p95'].values[0]
        min = df[(df.Region==region)&(df.Drought==drought)&(df.Stage==period)]['SBC_min'].values[0]
        max = df[(df.Region==region)&(df.Drought==drought)&(df.Stage==period)]['SBC_max'].values[0]
        Point_range(ax,region,mean,min,q5,mean,q95,max)
    ax.set_xlim([0,0.57])
    ax.set_ylim([5.5,0.5])
    ax.tick_params(axis='x', length=4, width=1, pad=2, direction='out')
    ax.tick_params(axis='y', length=4, width=1, pad=2, direction='out')
    ax.set_xticks([0,0.1,0.2,0.3,0.4,0.5])
    ax.set_yticks([1,2,3,4,5])
    if drought=='ed':
        ax.set_xticklabels(labels=[0,0.1,0.2,0.3,0.4,0.5],rotation=0,size=8,ha='center')
        ax.text(0.5, -0.14,'Soil buffering capacity '+r'(t $\mathregular{ha^{-1}}$)', size=8, va='center', ha='center', rotation=0,transform=ax.transAxes)
    else:
        ax.set_xticklabels(labels=[],rotation=0,size=8,ha='center')
        text = {'hist':'History period','ssp245':'Future period under SSP245','ssp585':'Future period under SSP585'}[period]
        ax.text(0.5, 1.06,text, size=8, va='center', ha='center', rotation=0,transform=ax.transAxes)
    if period=='hist':
        ax.set_yticklabels(labels=['NEC','NWC','NCP','SWC','SEC'],rotation=0,size=8,ha='right')
        text = {'ed':'Extreme drought','md':'Mild-to-moderate drought'}[drought]
        ax.text(-0.19, 0.5, text, size=10, va='center', ha='right', rotation=90,transform=ax.transAxes)
    else:
        ax.set_yticklabels(labels=[],rotation=0,size=8,ha='right')



# ++++++++++++ Uncertainty ++++++++++++
if __name__ == '__main__':
    ax1,ax2,ax3,bx1,bx2,bx3 = subpic()
    for i in [1,2,3]:
        period = ['hist','ssp245','ssp585'][i-1]
        Plot('md',period,eval(f'ax{i}'))
        Plot('ed',period,eval(f'bx{i}'))
    plt.savefig(PATH + f'\\Figures\\Fig.S_Uncertainty.jpg', dpi=800)
    os.startfile(PATH + f'\\Figures\\Fig.S_Uncertainty.jpg')
    plt.close('all')
