# -*- coding: utf-8 -*-
# @Time : 2020/3/15 12:46 
# @Author : 永
# @File : get_data.py 
# @Software: PyCharm

import os
import pandas as pd
import datetime as dt
import numpy as np

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DATA_DIR = os.path.join(BASE_DIR, 'data')

def ensure_data_dir():
    if not os.path.exists(DATA_DIR):
        os.makedirs(DATA_DIR)
    return DATA_DIR

def get_csv_path(stockcode, sub_dir=''):
    ensure_data_dir()
    if sub_dir:
        path = os.path.join(DATA_DIR, sub_dir, stockcode + '.csv')
    else:
        path = os.path.join(DATA_DIR, stockcode + '.csv')
    return path

def generate_sample_data(stockcode, name='示例股票', start_date='2019-01-01', end_date='2020-03-02'):
    dates = pd.date_range(start=start_date, end=end_date, freq='B')
    np.random.seed(42)
    
    base_price = np.random.uniform(10, 100)
    returns = np.random.normal(0.001, 0.02, len(dates))
    prices = base_price * np.cumprod(1 + returns)
    
    data = {
        '日期': dates.strftime('%Y-%m-%d'),
        '股票代码': [stockcode] * len(dates),
        '名称': [name] * len(dates),
        '收盘价': prices.round(2),
        '最高价': (prices * (1 + np.random.uniform(0, 0.03, len(dates)))).round(2),
        '最低价': (prices * (1 - np.random.uniform(0, 0.03, len(dates)))).round(2),
        '开盘价': (prices * (1 + np.random.uniform(-0.02, 0.02, len(dates)))).round(2),
        '前收盘': np.concatenate([[base_price], prices[:-1]]).round(2),
        '涨跌额': np.concatenate([[0], np.diff(prices)]).round(2),
        '涨跌幅': np.concatenate([[0], np.diff(prices) / prices[:-1] * 100]).round(2),
        '换手率': np.random.uniform(0.1, 5, len(dates)).round(2),
        '成交量': np.random.randint(1000000, 10000000, len(dates)),
        '成交金额': (prices * np.random.randint(1000000, 10000000, len(dates))).round(2),
        '总市值': (prices * np.random.randint(100000000, 1000000000, len(dates))).round(2),
        '流通市值': (prices * np.random.randint(50000000, 500000000, len(dates))).round(2)
    }
    
    df = pd.DataFrame(data)
    return df

def getdata(stockcode, start, end):
    path = get_csv_path(stockcode)
    
    if not os.path.exists(path):
        print(f"警告: 数据文件 {path} 不存在，正在生成示例数据...")
        df = generate_sample_data(stockcode)
        df.to_csv(path, index=False, encoding='gbk')
        print(f"示例数据已保存到: {path}")
    
    try:
        rawdata = pd.read_csv(path, parse_dates=True, encoding='gbk')
    except IOError:
        raise Exception(f'读取数据文件时出错: ' + path)
    
    df = rawdata.copy()
    df['日期'] = pd.to_datetime(df['日期']).dt.date
    
    start_date = pd.to_datetime(start).date()
    end_date = pd.to_datetime(end).date()
    
    df = df[(df['日期'] >= start_date) & (df['日期'] <= end_date)]
    
    df = df[~df['成交量'].astype(str) != '0']
    
    columns_to_drop = ['股票代码', '前收盘', '涨跌额', '涨跌幅', '换手率',
                      '成交金额', '总市值', '流通市值']
    existing_columns = [col for col in columns_to_drop if col in df.columns]
    if existing_columns:
        df.drop(existing_columns, axis=1, inplace=True)
    
    df = df.rename(columns={
        '日期': 'DataTime',
        '名称': 'Name',
        '收盘价': 'Close',
        '最高价': 'High',
        '最低价': 'Low',
        '开盘价': 'Open',
        '成交量': 'volumns'
    })
    
    order = ['DataTime', 'Name', 'Open', 'High', 'Low', 'Close', 'volumns']
    df = df[order]
    df = df.reset_index(drop=True)
    df.sort_values(by='DataTime', ascending=True, inplace=True)
    df = df.reset_index(drop=True)
    
    return df

def getdata2(stockcode):
    startdate = dt.date(2019, 2, 18)
    enddate = dt.date(2020, 3, 2)
    
    index_names = {
        '000001': '上证指数',
        '399001': '深证成指',
        '399300': '沪深300'
    }
    name = index_names.get(stockcode, '指数')
    
    path = get_csv_path(stockcode, '沪深行情')
    data_dir = os.path.dirname(path)
    if not os.path.exists(data_dir):
        os.makedirs(data_dir)
    
    if not os.path.exists(path):
        print(f"警告: 数据文件 {path} 不存在，正在生成示例数据...")
        df = generate_sample_data(stockcode, name=name, 
                                   start_date='2019-02-18', 
                                   end_date='2020-03-02')
        df.to_csv(path, index=False, encoding='gbk')
        print(f"示例数据已保存到: {path}")
    
    try:
        data = open(path, 'r', encoding='GBK')
        file = pd.read_csv(data)
        df = pd.DataFrame(file)
        df['日期'] = pd.to_datetime(df['日期']).dt.date
        df = df[(df['日期'] >= startdate) & (df['日期'] <= enddate)]
    except Exception as e:
        print(f"读取文件出错: {e}")
        df = generate_sample_data(stockcode, name=name,
                                   start_date='2019-02-18',
                                   end_date='2020-03-02')
        df['日期'] = pd.to_datetime(df['日期']).dt.date
        df = df[(df['日期'] >= startdate) & (df['日期'] <= enddate)]
    
    columns_to_drop = ['股票代码', '前收盘', '涨跌额', '涨跌幅', '成交金额']
    existing_columns = [col for col in columns_to_drop if col in df.columns]
    if existing_columns:
        df.drop(existing_columns, axis=1, inplace=True)
    
    df = df.rename(columns={
        '日期': 'DataTime',
        '名称': 'Name',
        '收盘价': 'Close',
        '最高价': 'High',
        '最低价': 'Low',
        '开盘价': 'Open',
        '成交量': 'volumns'
    })
    
    order = ['DataTime', 'Name', 'Open', 'High', 'Low', 'Close', 'volumns']
    df = df[order]
    df = df.reset_index(drop=True)
    df.sort_values(by='DataTime', ascending=True, inplace=True)
    df = df.reset_index(drop=True)
    
    return df

def getdata3(stockcode, start, end):
    path = get_csv_path(stockcode)
    
    if not os.path.exists(path):
        print(f"警告: 数据文件 {path} 不存在，正在生成示例数据...")
        df = generate_sample_data(stockcode)
        df.to_csv(path, index=False, encoding='gbk')
        print(f"示例数据已保存到: {path}")
    
    try:
        rawdata = pd.read_csv(path, parse_dates=True, encoding='gbk')
    except IOError:
        raise Exception(f'读取数据文件时出错: ' + path)
    
    df = rawdata.copy()
    df['日期'] = pd.to_datetime(df['日期']).dt.date
    
    start_date = pd.to_datetime(start).date()
    end_date = pd.to_datetime(end).date()
    
    df = df[(df['日期'] >= start_date) & (df['日期'] <= end_date)]
    
    df = df[~df['成交量'].astype(str) != '0']
    
    return df

def getdata4(stockcode):
    startdate = dt.date(2015, 2, 18)
    enddate = dt.date(2020, 3, 2)
    
    path = get_csv_path(stockcode)
    
    if not os.path.exists(path):
        print(f"警告: 数据文件 {path} 不存在，正在生成示例数据...")
        df = generate_sample_data(stockcode, 
                                   start_date='2015-02-18', 
                                   end_date='2020-03-02')
        df.to_csv(path, index=False, encoding='gbk')
        print(f"示例数据已保存到: {path}")
    
    try:
        data = open(path, 'r', encoding='GBK')
        file = pd.read_csv(data)
        df = pd.DataFrame(file)
        df['日期'] = pd.to_datetime(df['日期']).dt.date
        df = df[(df['日期'] >= startdate) & (df['日期'] <= enddate)]
    except Exception as e:
        print(f"读取文件出错: {e}")
        df = generate_sample_data(stockcode,
                                   start_date='2015-02-18',
                                   end_date='2020-03-02')
        df['日期'] = pd.to_datetime(df['日期']).dt.date
        df = df[(df['日期'] >= startdate) & (df['日期'] <= enddate)]
    
    columns_to_drop = ['股票代码', '前收盘', '涨跌额', '涨跌幅', '成交金额']
    existing_columns = [col for col in columns_to_drop if col in df.columns]
    if existing_columns:
        df.drop(existing_columns, axis=1, inplace=True)
    
    df = df.rename(columns={
        '日期': 'DataTime',
        '名称': 'Name',
        '收盘价': 'Close',
        '最高价': 'High',
        '最低价': 'Low',
        '开盘价': 'Open',
        '成交量': 'volumns'
    })
    
    order = ['DataTime', 'Name', 'Open', 'High', 'Low', 'Close', 'volumns']
    df = df[order]
    df = df.reset_index(drop=True)
    df.sort_values(by='DataTime', ascending=True, inplace=True)
    df = df.reset_index(drop=True)
    
    return df





