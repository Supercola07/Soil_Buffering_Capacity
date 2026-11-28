#%%
import os
import pandas as pd
import matplotlib.pyplot as plt
from Global_variables import PATH
from matplotlib.patches import Rectangle
plt.rcParams['font.family'] = 'Times New Roman'
plt.rcParams['font.size'] = 6


def subpic():
    fig = plt.figure(figsize=[6.69,4], dpi=500)
    left = 0.056
    bottom = 0.01
    w = 0.165
    h = 0.47
    sw = 0.028
    sh = 0.01
    ax1 = plt.axes([left,         bottom+1*(h+sh),w,h])
    ax2 = plt.axes([left+1*(w+sw),bottom+1*(h+sh),w,h])
    ax3 = plt.axes([left+2*(w+sw),bottom+1*(h+sh),w,h])
    ax4 = plt.axes([left+3*(w+sw),bottom+1*(h+sh),w,h])
    ax5 = plt.axes([left+4*(w+sw),bottom+1*(h+sh),w,h])
    bx1 = plt.axes([left,         bottom,w,h])
    bx2 = plt.axes([left+1*(w+sw),bottom,w,h])
    bx3 = plt.axes([left+2*(w+sw),bottom,w,h])
    bx4 = plt.axes([left+3*(w+sw),bottom,w,h])
    bx5 = plt.axes([left+4*(w+sw),bottom,w,h])
    for i in range(5):
        text1 = ['a','b','c','d','e'][i]
        text2 = ['f','g','h','i','j'][i]
        eval(f'ax{i+1}').text(0.1,0.94,text1,size=15,fontweight='bold',ha='center',va='center',rotation=0,transform=eval(f'ax{i+1}').transAxes)
        eval(f'bx{i+1}').text(0.1,0.94,text2,size=15,fontweight='bold',ha='center',va='center',rotation=0,transform=eval(f'bx{i+1}').transAxes)
    return ax1,ax2,ax3,ax4,ax5,bx1,bx2,bx3,bx4,bx5
def Plot_box(region,drought,axis):
    def box(position,boxwidth,values,ax,colorline,colorbox):
        lw = 0.1
        mean_lw = 0.5
        boxprops = dict(linewidth=lw, color='black')
        meanprops = dict(color=colorline, linewidth=mean_lw,linestyle='-')
        whiskerprops = dict(color='black', linewidth=lw)
        capprops = dict(color='black', linewidth=lw)
        box = ax.boxplot(values, positions=[position], whis=[10, 90], showfliers=False, vert=True,
                          patch_artist=True, widths=boxwidth, boxprops=boxprops,
                          showmeans=True, meanline=True, meanprops=meanprops, medianprops={'linestyle': 'None'},
                          whiskerprops=whiskerprops, capprops=capprops)
        box['boxes'][0].set_facecolor(colorbox)
    def buffer(position,min,max,ax,color,text):
        c = 'red'
        ax.plot((position,position),(min,min),'o',ms=1,color=c,zorder=2)
        ax.plot((position,position),(min,max),'-',linewidth=1,color=color,zorder=1)
        ax.plot((position,position),(max,max),'o',ms=1,color=c,zorder=2)
        ax.text(position, (min+max)/2,text, size=5, ha='center', va='center', rotation=270)
    def legend(y,x,period,ax):
        height = 0.035
        width = 0.5
        color = {'hist':'#9CBBFF','ssp245':"#BEF75C",'ssp585':'#FDE725'}[period]
        ax.add_patch(Rectangle((x, y-0.5*height), width, height,facecolor=color,edgecolor='black',linewidth=0.3))
        text = {'hist':'History','ssp245':'SSP245','ssp585':'SSP585'}[period]
        ax.text(x+0.8,y,text,size=5,ha='left',va='center',rotation=0)
    
    # ----- Boxplot -----
    df = pd.read_csv(PATH + f'\\3_Chapter3_Soil_buffer\\4_Soil_buffer\\ALL\\Region{region}.csv', header=0)
    width=0.2
    for p in range(1,11):
        d = df[df['box']==p]
        p1 = p-width
        p2 = p
        p3 = p+width
        hist = d[f'SSP585_hist_{drought}'].values
        ssp245 = d[f'SSP245_futu_{drought}'].values
        ssp585 = d[f'SSP585_futu_{drought}'].values
        box(p1,width,hist,  axis,colorline='#4D619E',colorbox='#9CBBFF')
        box(p2,width,ssp245,axis,colorline='#003C30',colorbox='#BEF75C')
        box(p3,width,ssp585,axis,colorline='#FD8D3C',colorbox='#FDE725')
    # ----- Buffering capacity -----
    data = pd.read_csv(PATH + f'\\3_Chapter3_Soil_buffer\\4_Soil_buffer\\ALL\\Region{region}_information.csv', header=0,index_col=0)
    axis.fill_between([10.5,13.5], -5, 0, color='lightgray', edgecolor='none', alpha=1)
    delta_hist = 0
    for i in [0,1,2]:
        p = [11,12,13][i]
        color = ['#9CBBFF','#BEF75C','#FDE725'][i]
        target = [f'SSP585_hist_{drought}',f'SSP245_futu_{drought}',f'SSP585_futu_{drought}'][i]
        min = data.loc[target,'Min']
        max = data.loc[target,'Max']
        delta = data.loc[target,'Buffer']
        if i == 0:
            delta_hist = delta
            text = f'{delta:.2f} ' + r't $\mathregular{ha^{-1}}$'
        else:
            pct = (delta-delta_hist)/delta_hist*100
            if pct > 0: sb = '+'
            else: sb = '-'
            text = f'{delta:.2f} ' + r't $\mathregular{ha^{-1}}$' + f'({sb}{abs(pct):.1f}%)'
        buffer(p,min,max,axis,color,text)
    # ----- Opt -----
    axis.set_xlim(0.5,13.5)
    axis.set_xticks([])
    axis.set_xticklabels(labels=[])
    axis.tick_params(axis='x', which='both', bottom=True, labelbottom=True, top=False, labeltop=False)
    if drought=='md':
        ylim = {1:[-0.85,-0.63],2:[-1.42,-1.1],3:[-2.15,-1.25],4:[-0.58,-0.23],5:[-1.8,-0.9]}[region]
        yticks = {1:[-0.82,-0.8,-0.78,-0.76,-0.74,-0.72,-0.7,-0.68,-0.66,-0.64],
                  2:[-1.40,-1.35,-1.3,-1.25,-1.2,-1.15,-1.1],
                  3:[-2,-1.9,-1.8,-1.7,-1.6,-1.5,-1.4,-1.3],
                  4:[-0.55,-0.5,-0.45,-0.4,-0.35,-0.3,-0.25],
                  5:[-1.7,-1.6,-1.5,-1.4,-1.3,-1.2,-1.1,-1.0,-0.9]}[region]
    else:
        ylim = {1:[-2.5,-2.2], 2:[-2.75,-2.2],3:[-4.35,-3.68],4:[-1.9,-1.1],5:[-3.53,-2.75]}[region]
        yticks = {1:[-2.45,-2.4,-2.35,-2.3,-2.25,-2.2],
                  2:[-2.7,-2.6,-2.5,-2.4,-2.3,-2.2],
                  3:[-4.3,-4.2,-4.1,-4,-3.9,-3.8,-3.7],
                  4:[-1.8,-1.7,-1.6,-1.5,-1.4,-1.3,-1.2,-1.1],
                  5:[-3.4,-3.3,-3.2,-3.1,-3.0,-2.9,-2.8]}[region]
    axis.set_ylim(ylim[0],ylim[1])
    axis.set_yticks(yticks)
    axis.set_yticklabels(labels=yticks, size=5.5,rotation=0)
    axis.tick_params(axis='x', length=2, width=0.5, pad=1, direction='out')
    axis.tick_params(axis='y', length=1, width=0.5, pad=0.5, direction='out')
    axis.spines['top'].set_visible(False)
    axis.spines['right'].set_visible(False)
    axis.spines['bottom'].set_visible(False)
    axis.spines['left'].set_linewidth(0.5)
    axis.spines['left'].set_bounds(yticks[0], yticks[-1])
    if drought=='md':
        region_name={1:'NEC',2:'NWC',3:'NCP',4:'SWC',5:'SEC'}[region]
        axis.text(0.5,1.05,region_name,size=8,ha='center',va='center',fontweight='bold',transform=axis.transAxes)
    if region==1:
        if drought == 'md':
            axis.text(-0.31,0.5,'Maize yield loss under MD '+r'(t $\mathregular{ha^{-1}}$)',size=7,ha='left',va='center',rotation=90,transform=axis.transAxes)
        else:
            axis.text(-0.31,0.5,'Maize yield loss under ED '+r'(t $\mathregular{ha^{-1}}$)',size=7,ha='left',va='center',rotation=90,transform=axis.transAxes)
    # ----- legend -----
    if region==5 and drought=='md':
        legend(-1.55,7,'hist',axis)
        legend(-1.60,7,'ssp245',axis)
        legend(-1.65,7,'ssp585',axis)
    # ----- X ticks -----
    color = '#967200'
    yh = 0.05
    ymin, ymax = ylim[0],ylim[1]
    y1 = ymin+ 0.001*(ymax-ymin)
    y2 = yh*(ymax-ymin) + y1
    for i in range(0,10):
        axis.fill_between([i+0.5,i+1+0.5], [y1,y1], [y2,y2], color=color, edgecolor='black',linewidth=0, alpha=0.1+0.09*i)
        axis.plot([i+0.5, i+1+0.5, i+1+0.5, i+0.5, i+0.5],[y1, y1, y2, y2, y1],color='black',linewidth=0.2)
    y3 = y2+0.02*(ymax-ymin)
    axis.annotate('',  xy=(10.5, y3), xytext=(5, y3),arrowprops=dict(arrowstyle='->', color='#967200', lw=0.75))
    axis.text(10, y3, 'Better soil', size=7, ha='right', va='bottom',rotation=0)



# ++++++++++++ Fig.4 ++++++++++++
if __name__ == '__main__':
    ax1,ax2,ax3,ax4,ax5,bx1,bx2,bx3,bx4,bx5 = subpic()
    for region in [1,2,3,4,5]:
        Plot_box(region,'md',eval(f'ax{region}'))
        Plot_box(region,'ed',eval(f'bx{region}'))
    plt.savefig(PATH + f'\\Figures\\Fig.4.jpg', dpi=600)
    os.startfile(PATH + f'\\Figures\\Fig.4.jpg')
    plt.close('all')