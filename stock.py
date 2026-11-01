
from urllib.request import urlopen
from bs4 import BeautifulSoup
import requests
import os 
import io
import datetime
import pandas as pd
from requests import get
import itertools
from functools import reduce
import seaborn as sns
import matplotlib.pyplot as plt
import numpy as np
from flask import Flask
from flask import Flask, send_file, make_response, render_template
import time 
import datetime
from datetime import date , timedelta
import warnings
warnings.filterwarnings("ignore")
import yfinance as yf 


# In[7]:


headers = ({'User-Agent':
            'Mozilla/5.0 (Windows NT 6.1) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/41.0.2228.0 Safari/537.36'})
symbol=['s-p-cnx-nifty','cnx-auto','cnx-pharma','cnx-metal','cnx-fmcg','bank-nifty','cnx-psu-bank','cnx-mnc','cnx-it','cnx-finance','cnx-energy','cnx-media']
df1=[]
end = str(date.today())
start = str(date.today() - timedelta(days=1825))
d1 = datetime.datetime.strptime(end,"%Y-%m-%d")
d2 = datetime.datetime.strptime(start,"%Y-%m-%d")
end = int(datetime.datetime.timestamp(d1))
start = int(datetime.datetime.timestamp(d2))
for i in symbol:
  url="https://in.investing.com/indices/"+str(i)+"-historical-data?end_date="+str(end)+"&interval_sec=monthly&st_date="+str(start)+""
  response = get(url,headers=headers)
  soup=BeautifulSoup(response.text,"lxml")
  rows=soup.find_all('tr')
  listrows=[]
  import re
  for row in rows:
    cells = row.find_all('td')
    strcells=str(cells)
    clean=re.compile('<.*?>')
    clean2=(re.sub(clean,' ',strcells))
    listrows.append(clean2)
  df=pd.DataFrame(listrows)
  df=df[0].str.split("\n",expand=True)
  df=df[[1,13]]
  df=df.dropna()
  df[13]=df[13].str.replace("%","")
  df[1] = pd.to_datetime(df[1])
  df[13] = pd.to_numeric(df[13])
  df.columns=['Date',i]
  df1.append(df)


Chg =reduce(lambda left,right: pd.merge(left,right,on=['Date'],how='outer'),df1)
Chg['year']=pd.DatetimeIndex(Chg['Date']).year
Chg['month']=pd.DatetimeIndex(Chg['Date']).month
Chg.columns = ['Date', 'Nifty', 'Auto', 'Pharma', 'Metal',
       'FMCG', 'Bank', 'Psu_Bank', 'MNC', 'IT',
       'Finance', 'Energy', 'Media', 'year', 'month']

def heatmap():
    plt.figure(figsize=(25,20))
    heatmap=sns.heatmap(Chg.loc[:,Chg.columns[0:13]].corr(),cmap="cool",annot=True,annot_kws={"size": 18,"color":'black'},linewidth=0.5,cbar_kws={'extend':'max','extendfrac':0.1,"drawedges":True})
    plt.title("Sector wise Correlation\n", size=30)
    heatmap.set_xticklabels(heatmap.get_xticklabels(),rotation=90,size=20)
    heatmap.set_yticklabels(heatmap.get_yticklabels(),rotation=0,size=20)
    bytes_image = io.BytesIO()
    plt.savefig(bytes_image, format='png')
    bytes_image.seek(0)
    return bytes_image

def changegraph(i):
    Chg[['month',i,'Nifty']].groupby(['month']).mean().plot(kind="bar",figsize=(15,8),edgecolor="black")
    plt.title(f"Monthly Change % of {i} against Nifty\n",size=20)
    plt.ylabel("Change %",size=15)
    plt.xlabel("Month",size=15)
    bytes_image = io.BytesIO()
    plt.savefig(bytes_image, format='png')
    bytes_image.seek(0)
    return bytes_image

def companywise(i,sect):
    df=yf.download(i,period='5y',interval='1mo')
    df.reset_index(inplace=True)
    df=df.dropna()
    df['Range']=df['High']-df['Low']
    df['symbol']=i.split(".")[0]
    df[i]=(df['Close'].pct_change())*100
    df=df[::-1]
    df=df[1:]
    df.reset_index(drop=True,inplace=True)
    df_chg = df[['Date',i]]
    df_chg['Nifty']=Chg['Nifty']
    df_chg[sect]=Chg[sect]
    df_chg['year']=pd.DatetimeIndex(df_chg['Date']).year
    df_chg['month']=pd.DatetimeIndex(df_chg['Date']).month
    df_chg[['month','Nifty',sect,i]].groupby(['month']).mean().plot(kind="bar",figsize=(15,8),edgecolor="black")
    plt.title(f"Monthly change% of {i} agaist {sect} and Nifty\n",size=20)
    plt.ylabel("Change % in Price",size=20)
    plt.xlabel("Month",size=20)
    bytes_image = io.BytesIO()
    plt.savefig(bytes_image, format='png')
    bytes_image.seek(0)
    return bytes_image

def rangeplot(i):
  df=yf.download(i,period='5y')
  df.reset_index(inplace=True)
  df=df.dropna()
  df.reset_index(inplace=True)
  df['Range']=df['High']-df['Low']
  df['symbol']=i.split(".")[0]
  x=i.split(".")[0]
  df['Change_%']=(df['Close'].pct_change())*100
  fig,a =  plt.subplots(3,figsize=(15,25))
  a[0].plot(df['Date'],df['Close'],color='green',linewidth=3)
  a[0].set_facecolor("lavender")
  a[0].set_title(f"Trend of {x} over the years\n")
  a[1].hist(df[df['symbol']==i.split(".")[0]]['Range'],bins=15,edgecolor="black",align='mid',color="violet")
  a[2].hist(df[df['symbol']==i.split(".")[0]]['Change_%'],bins=15,edgecolor="black",align='mid',color="violet")
  a[1].set_facecolor("lavender")
  a[2].set_facecolor("lavender")
  a[1].set_title(f"Daily Spread of {x}\n")
  a[2].set_title(f"Daily Change % of {x}\n")
  bytes_image = io.BytesIO()
  plt.savefig(bytes_image, format='png')
  bytes_image.seek(0)
  return bytes_image
