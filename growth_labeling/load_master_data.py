import os
import pandas as pd
# from config_file_main import config
# from signalwhisperer.test_strength_indicators.load_stock import load_stock_data
# from utils.db_utils import load_stock_data_from_db
import traceback

def load_stock_data(candle,config):
    # file_name = config['path_mapping'][candle]+config['stock_name']+'.csv'
    file_path = os.path.join(config['path_mapping'][candle], config['stock_name'] + '.csv')
    col = ['date','open','high','low','close','volume']
    stock_data = pd.read_csv(file_path,names=col,skiprows=1)
    # stock_data.drop(index=[0,1],inplace=True)
    # stock_data.rename(columns={'Price':'Date'},inplace=True)
    stock_data['date']=pd.to_datetime(stock_data['date'])
    stock_data.columns = ['Date','Open','High','Low','Close','Volume']
    stock_data.set_index('Date',inplace=True)
    b = stock_data[stock_data.index >= config['start_date']]
    # print(b.head())
    # b = b[~b.index.duplicated(keep='first')]
    b.index = b.index.round('min')
    b = b[~b.index.duplicated(keep='first')].sort_index()
    # print(f'lsd {b.head()}')
    return b


# def load_stock_data(candle,config):
#     #THIS IS TEMP ADDED TO READ SIGNALS 
#       # file_name = config['path_mapping'][candle]+config['stock_name']+'.csv'
#     file_path = os.path.join(config['path_mapping'][candle], config['stock_name'] + '.csv')
#     col = ['date','open','high','low','close','volume']
#     stock_data = pd.read_csv(file_path)
#     print(stock_data.columns) 
#     # stock_data.drop(index=[0,1],inplace=True)
#     # stock_data.rename(columns={'Price':'Date'},inplace=True)
#     stock_data['date']=pd.to_datetime(stock_data['Date'])
#     # stock_data.columns = ['Date','Open','High','Low','Close','Volume']
#     stock_data.set_index('Date',inplace=True)
#     b = stock_data[stock_data.index >= config['start_date']]
#     # print(b.head())
#     # b = b[~b.index.duplicated(keep='first')]
#     b.index = b.index.round('min')
#     b = b[~b.index.duplicated(keep='first')].sort_index()
#     # print(f'lsd {b.head()}')
#     return b

def load_master_stock_data(short_candle,long_candle,stock_list,config):
    master_stock_data = {}
    use_db = config['use_db']
    print(f"Use db is {use_db}")
    for stock_name in stock_list:
        if not use_db:
            try:
                master_stock_data[stock_name] = {}
                config['stock_name'] = stock_name
                stock_data_short = load_stock_data(short_candle, config)
                master_stock_data[stock_name][short_candle] = stock_data_short
                # print(f'lsd {stock_data_short.head()}')
                for candle in config['candles_to_use']:
                    if candle != short_candle:
                        try:
                            stock_data_candle = load_stock_data(candle, config)
                            master_stock_data[stock_name][candle] = stock_data_candle
                            
                        except Exception as ex:
                            print(f"Error loading additional candle {candle} for {stock_name}: {ex} - Skipped")

                
                # master_stock_data[stock_name] = {
                #     short_candle: stock_data_short,
                #     long_candle: stock_data_long
                # }
                # print(f"Loaded {stock_name}, {master_stock_data}")

            except Exception as ex:
                traceback.print_exc()
                print(f"Error loading 1 {stock_name}: {ex} - Skipped")
        else:
            try:
                config['stock_name'] = stock_name
                stock_data_short = load_stock_data_from_db(short_candle,config)
                stock_data_long = load_stock_data_from_db(long_candle,config)
                master_stock_data[stock_name] = {
                    short_candle: stock_data_short,
                    # long_candle: stock_data_long
                }
                print(f"Loaded {stock_name}")

            except Exception as ex:
                traceback.print_exc()
                print(f"Error loading 2 {stock_name}: {ex} - Skipped")
    # print(master_stock_data)
    return master_stock_data
