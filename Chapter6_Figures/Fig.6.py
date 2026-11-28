#%%
import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from Global_variables import PATH
plt.rcParams['font.family'] = 'Times New Roman'
plt.rcParams['font.size'] = 6

def subpic():
    fig = plt.figure(figsize=[6.69,5.5], dpi=500)
    left = 0.055
    bottom = 0.07
    w = 0.16
    sw = 0.035
    h1 = 0.3
    h2 = 0.3
    sh1 = 0.01
    sh2 = 0.005
    ax1 = plt.axes([left,         bottom+h2+sh2+h2+sh1,w,h1])
    ax2 = plt.axes([left+1*(w+sw),bottom+h2+sh2+h2+sh1,w,h1])
    ax3 = plt.axes([left+2*(w+sw),bottom+h2+sh2+h2+sh1,w,h1])
    ax4 = plt.axes([left+3*(w+sw),bottom+h2+sh2+h2+sh1,w,h1])
    ax5 = plt.axes([left+4*(w+sw),bottom+h2+sh2+h2+sh1,w,h1])
    bx1 = plt.axes([left,         bottom+h2+sh2,w,h2])
    bx2 = plt.axes([left+1*(w+sw),bottom+h2+sh2,w,h2])
    bx3 = plt.axes([left+2*(w+sw),bottom+h2+sh2,w,h2])
    bx4 = plt.axes([left+3*(w+sw),bottom+h2+sh2,w,h2])
    bx5 = plt.axes([left+4*(w+sw),bottom+h2+sh2,w,h2])
    cx1 = plt.axes([left,         bottom, w,h2])
    cx2 = plt.axes([left+1*(w+sw),bottom, w,h2])
    cx3 = plt.axes([left+2*(w+sw),bottom, w,h2])
    cx4 = plt.axes([left+3*(w+sw),bottom, w,h2])
    cx5 = plt.axes([left+4*(w+sw),bottom, w,h2])
    for i in range(5):
        text1 = ['a','b','c','d','e'][i]
        text2 = ['f','g','h','i','j'][i]
        text3 = ['k','l','m','n','o'][i]
        eval(f'ax{i+1}').text(0.1,0.94,text1,size=15,fontweight='bold',ha='center',va='center',rotation=0,transform=eval(f'ax{i+1}').transAxes)
        eval(f'bx{i+1}').text(0.1,0.94,text2,size=15,fontweight='bold',ha='center',va='center',rotation=0,transform=eval(f'bx{i+1}').transAxes)
        eval(f'cx{i+1}').text(0.1,0.94,text3,size=15,fontweight='bold',ha='center',va='center',rotation=0,transform=eval(f'cx{i+1}').transAxes)
    return ax1,ax2,ax3,ax4,ax5,bx1,bx2,bx3,bx4,bx5,cx1,cx2,cx3,cx4,cx5
def Plot_part1(region,ax):
    def get_values(region,drought,period,target):
        period_name = {'hist':'hist','ssp245':'futu_ssp245','ssp585':'futu_ssp585'}[period]
        df = pd.read_csv(PATH + '\\4_Chapter4_Driving\\2_Driving\\Part1.csv')
        d = df[(df['Region']==region)&(df['Drought']==drought)&(df['Period']==period_name)]
        value = d[target].values[0]
        lo = d[f'{target}_lo'].values[0]
        hi = d[f'{target}_hi'].values[0]
        text = ''
        if period != 'hist':
            period_name = {'ssp245':245,'ssp585':585}[period]
            df = pd.read_csv(PATH + '\\4_Chapter4_Driving\\2_Driving\\Part1_delta.csv')
            d = df[(df['Region']==region)&(df['Drought']==drought)&(df['Scenario']==period_name)]
            dlo = d[f'd{target}_lo'].values[0]
            dhi = d[f'd{target}_hi'].values[0]
            if dlo*dhi > 0:
                text = '*'
            else:
                text = 'ns'
        return value,lo,hi,text
    def Optimisation(region,ax):
        ax.tick_params(axis='y', pad=1, width=0.5, length=2)
        ax.tick_params(axis='x', pad=1, width=0.5, length=2)
        ylim ={1:[-0.025,0.05],2:[-0.03,0.06],3:[-0.06,0.12],4:[-0.04,0.08],5:[-0.065,0.13]}[region]
        ax.set_ylim(ylim)
        ax.plot((1,7),(0,0),'-',color='black',linewidth=0.5,zorder=-1)
        ax.plot((10,16),(0,0),'-',color='black',linewidth=0.5,zorder=-1)
        yticks ={1:[0,0.01,0.02,0.03,0.04,0.05],
                 2:[-0.02,-0.01,0,0.01,0.02,0.03,0.04,0.05,0.06],
                 3:[-0.06,-0.04,-0.02,0,0.02,0.04,0.06,0.08,0.1,0.12],
                 4:[0,0.01,0.02,0.03,0.04,0.05,0.06,0.07],
                 5:[0,0.02,0.04,0.06,0.08,0.1,0.12]}[region]
        ax.set_yticks(yticks)
        ax.set_yticklabels(labels=yticks, size=6,rotation=0)
        ax.set_xticks([])
        ax.set_xticklabels(labels=[], size=5, rotation=0)
        if region == 2 or region == 3:
            y1_pct = 0.30
            y2_pct = 0.25
            y1 = (ylim[-1]-ylim[0])*y1_pct+ylim[0]
            y2 = (ylim[-1]-ylim[0])*y2_pct+ylim[0]
            ax.text(2,y1,'SWI',size=6,ha='center',va='center',rotation=0,zorder=-1)
            ax.text(6,y1,'SNI',size=6,ha='center',va='center',rotation=0,zorder=-1)
            ax.text(4,y2,'MD',size=6,ha='center',va='center',rotation=0,zorder=-1)
            ax.text(15,y1,'SNI',size=6,ha='center',va='center',rotation=0,zorder=-1)
            ax.text(13.5,y2,'ED',size=6,ha='center',va='center',rotation=0,zorder=-1)
        else:
            y1_pct = 0.30
            y2_pct = 0.25
            y1 = (ylim[-1]-ylim[0])*y1_pct+ylim[0]
            y2 = (ylim[-1]-ylim[0])*y2_pct+ylim[0]
            ax.text(2,y1,'SWI',size=6,ha='center',va='center',rotation=0)
            ax.text(6,y1,'SNI',size=6,ha='center',va='center',rotation=0)
            ax.text(4,y2,'MD',size=6,ha='center',va='center',rotation=0)
            ax.text(11,y1,'SWI',size=6,ha='center',va='center',rotation=0)
            ax.text(15,y1,'SNI',size=6,ha='center',va='center',rotation=0)
            ax.text(13,y2,'ED',size=6,ha='center',va='center',rotation=0)
        ax.spines['top'].set_visible(False)
        ax.spines['bottom'].set_visible(False)
        ax.spines['right'].set_visible(False)
        ax.spines['left'].set_linewidth(0.5)
        ax.spines['left'].set_bounds(yticks[0], yticks[-1])
    def legend1(y,x,period,ax):
        hight = 0.003
        error = 0.001
        bottom = y-0.5*hight
        color = {'hist':'#8ecae6','ssp245':"#21bc29",'ssp585':'#fb8500'}[period]
        ax.bar(x, hight, bottom=bottom, color=color, edgecolor='black', linewidth=0.3,width=0.6,
               yerr=[[error],[error]], capsize=1,error_kw={'elinewidth':0.3,'capthick':0.3,'ecolor':'black'})
        text = {'hist':'History period','ssp245':'Future period of SSP245','ssp585':'Future period of SSP585'}[period]
        ax.text(x+0.7,y,text,size=5,ha='left',va='center',rotation=0)
    def legend2(y,x,period,ax):
        color = {'hist':'#8ecae6','ssp245':"#21bc29",'ssp585':'#fb8500'}[period]
        ax.errorbar(x,y, xerr=[[0.7],[0.7]],fmt='o',ms=2,color=color,ecolor=color,elinewidth=0.5,capsize=1.5)
        text = {'hist':'History period','ssp245':'Future period of SSP245','ssp585':'Future period of SSP585'}[period]
        ax.text(x+1.5,y,text,size=5,ha='left',va='center',rotation=0)
    
    p = 1
    for drought in ['md','ed']:
        for var in ['SWI','SNI']:
            for period in ['hist','ssp245','ssp585']:
                color = {'hist':'#8ecae6','ssp245':"#21bc29",'ssp585':'#fb8500'}[period]
                value,lo,hi,text = get_values(region,drought,period,var)
                ax.bar(p, value, color=color, edgecolor='black', linewidth=0.4,width=0.6,
                       yerr=[[value-lo],[hi-value]], capsize=1,error_kw={'elinewidth':0.4,'capthick':0.4,'ecolor':'black'})
                if region==3 and drought=='ed' and var=='SWI':
                    text_y = lo-0.001
                    ax.text(p,text_y,text,size=5,ha='center',va='top',rotation=0)
                else:
                    text_y = hi+0.001
                    ax.text(p,text_y,text,size=5,ha='center',va='bottom',rotation=0)
                p += 1
            p += 1
        p += 1
        Optimisation(region,ax)
        if region == 1:
            y1,t = -0.012,0.005
            legend1(y1, 1,'hist',ax)
            legend1(y1-t,1,'ssp245',ax)
            legend1(y1-2*t, 1,'ssp585',ax)
            ax.text(-0.33,0.5,r'Effect on yield loss (t $\mathregular{ha^{-1}}$ $\mathregular{SD^{-1}}$)',
                    size=7,ha='left',va='center',rotation=90,transform=ax.transAxes)
        elif region == 5:
            y1,t = -0.031,0.013
            legend2(y1, 4,'hist',ax)
            legend2(y1-t, 4,'ssp245',ax)
            legend2(y1-2*t, 4,'ssp585',ax)
def Plot_part2(region,drought,ax):
    def get_values(region,drought):
        df = pd.read_csv(PATH + '\\4_Chapter4_Driving\\2_Driving\\Part2.csv')
        hist   = df[(df['Region']==region)&(df['Drought']==drought)&(df['Period']=='hist')].copy()
        ssp245 = df[(df['Region']==region)&(df['Drought']==drought)&(df['Period']=='futu_ssp245')].copy()
        ssp585 = df[(df['Region']==region)&(df['Drought']==drought)&(df['Period']=='futu_ssp585')].copy()
        order = hist.sort_values('Contrib',ascending=False)['Indicator'].tolist()
        hist = hist.set_index('Indicator').loc[order]
        ssp245 = ssp245.set_index('Indicator').loc[order]
        ssp585 = ssp585.set_index('Indicator').loc[order]
        hist.reset_index(inplace=True)
        ssp245.reset_index(inplace=True)
        ssp585.reset_index(inplace=True)
        return hist,ssp245,ssp585
    def Optimisation(ylenth,drought,region,ax):
        ax.tick_params(axis='y', pad=1, width=0.5, length=2,labelsize=5)
        ax.tick_params(axis='x', pad=1, width=0.5, length=2)
        yticks = [i for i in range(ylenth)]
        ax.set_yticks(yticks)
        xlim = {1:[-0.015,0.021],2:[-0.018,0.022],3:[-0.03,0.04],4:[-0.025,0.028],5:[-0.04,0.07]}[region]
        xticks = {1:[-0.015,-0.01,-0.005,0,0.005,0.01,0.015,0.02],
                  2:[-0.015,-0.01,-0.005,0,0.005,0.01,0.015,0.02],
                  3:[-0.03,-0.02,-0.01,0,0.01,0.02,0.03,0.04],
                  4:[-0.02,-0.01,0,0.01,0.02],
                  5:[-0.04,-0.02,0,0.02,0.04,0.06]}[region]
        ax.set_xlim(xlim)
        ax.set_xticks(xticks)
        if drought=='md':
            ax.set_xticklabels(labels=[])
        else:
            ax.set_xticklabels(labels=xticks, size=6, rotation=45)
            ax.text(0.45,-0.14,r'Effect on yield loss (t $\mathregular{ha^{-1}}$ $\mathregular{SD^{-1}}$)',
                    size=6,ha='center',va='top',rotation=0,transform=ax.transAxes)
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        ax.spines['bottom'].set_linewidth(0.5)
        ax.spines['left'].set_linewidth(0.5)
        ax.spines['left'].set_bounds(yticks[0], yticks[-1])
        ax.spines['bottom'].set_bounds(xticks[0], xticks[-1])

    hist,ssp245,ssp585 = get_values(region,drought)
    y = np.arange(len(hist))
    shift = 0.2
    for q,color,offset,label in [(hist,'#8ecae6',-shift,'hist'),
                                 (ssp245,'#21bc29',0,'ssp245'),
                                 (ssp585,'#fb8500',shift,'ssp585')]:
        ax.errorbar(q['Contrib'],y+offset, xerr=[q['Contrib']-q['Contrib_lo'],q['Contrib_hi']-q['Contrib']],
                    fmt='o',ms=1.5,color=color,ecolor=color,elinewidth=0.5,capsize=1,label=label)
    ax.set_yticks(y)
    delta = pd.read_csv(PATH + '\\4_Chapter4_Driving\\2_Driving\\Part2_delta.csv')
    delta = delta[(delta['Region']==region)&(delta['Drought']==drought)&(delta['Scenario']==585)].set_index('Indicator')
    labels = [f'{v} (*)' if delta.loc[v,'Changed'] else f'{v} (ns)' for v in hist['Indicator']]
    ax.set_yticklabels(labels)
    ax.invert_yaxis()
    ax.axvline(0,color='gray',lw=0.4)
    ylenth = hist.shape[0]
    Optimisation(ylenth,drought,region,ax)


# ++++++++++++ Fig.6 ++++++++++++
if __name__ == '__main__':
    ax1,ax2,ax3,ax4,ax5,bx1,bx2,bx3,bx4,bx5,cx1,cx2,cx3,cx4,cx5 = subpic()
    for region in [1,2,3,4,5]: 
        Plot_part1(region,     eval(f'ax{region}'))
        Plot_part2(region,'md',eval(f'bx{region}'))
        Plot_part2(region,'ed',eval(f'cx{region}'))
    plt.savefig(PATH + '\\Figures\\Fig.6.jpg', dpi=600)
    os.startfile(PATH + '\\Figures\\Fig.6.jpg')
    plt.close('all')
