# growth_labeling/config.py

DEFAULT_GROWTH_CONFIG = {
    # indicator params
    "ema_fast": 9,
    "ema_slow": 21,
    "atr_len": 14,
    "persistence_window": 6,

    # growth detection params
    "min_len": 5,             # L_min: minimum bars in a growth period
    "forward_horizon": 8,     # H: bars ahead to check follow-through
    "min_forward_ret": 0.015, # 1.5% in horizon
    "min_persistence": 0.65,  # 65% bars above ema_fast
    "max_atr_pct": 0.05,      # optional: reject too explosive regimes (5%)
    "entry_check_first_n": 3, # look at first N bars for overextension
    "max_initial_spread": 0.02,  # 2% over slow structure
    "decay_floor": 0.2,       # lowest value during run
    "decay_mode": "linear",   # or "exp"

    # misc
    "direction_mode": "ema_slow",  # or "price_vs_slow"
}


import os
import configparser

BASE_PATH = os.path.dirname(os.path.abspath(__file__))

# Load dates from config.ini
strategy_config = configparser.ConfigParser()
strategy_config.read(os.path.join(BASE_PATH, 'config.ini'))
short_c = strategy_config.get('STRATEGY','short_c')
long_c = strategy_config.get('STRATEGY','long_c')
config = {
    'stock_name': None,
    'short_candle': short_c,
    'long_candle': long_c,
    'use_db':strategy_config.getboolean('STRATEGY','source_db',fallback=False),
    'path_mapping': {
        '1min': os.path.join(BASE_PATH, '..', 'raw_data_1minute_new'),
        '3min': os.path.join(BASE_PATH, '..', 'raw_data_3minute'),
        '5min': os.path.join(BASE_PATH, '..', 'raw_data_all_5min'),
        # '5min': os.path.join(BASE_PATH, '..', 'signal_samples'),
        '15min': os.path.join(BASE_PATH, '..', 'raw_data_all_15min'),
        '30min': os.path.join(BASE_PATH, '..', 'raw_data_30minute'),
        '60min': os.path.join(BASE_PATH, '..', 'raw_data_60minute'),
        'daily': os.path.join(BASE_PATH, '..', 'raw_data_full_daily'),
        'week': os.path.join(BASE_PATH, '..', 'raw_data_full_week')
    },
    'candles_to_use': {
            # f'{long_c}': [f'EMA_medium_{long_c}',f'EMA_long_high_{long_c}',f'EMA_short_{long_c}',f'MACD_12_26_9_{long_c}',f'MACDh_12_26_9_{long_c}',f'MACDs_12_26_9_{long_c}',f'RSI_{long_c}',f'RSI_prev_{long_c}',f'RSI_SMA_14_{long_c}',f'indicators_{long_c}',f'signals_{long_c}']
            # '15min':[],
            # 'daily':[]
    },
    'base_candle': short_c,
    'indexes': [],
    # 'start_date': '2021-01-01',
    # 'strategy_start_date': '2024-01-01',
    # 'strategy_end_date': '2025-01-01',
    'start_date': strategy_config.get('STRATEGY', 'start_date'),
    'strategy_start_date': strategy_config.get('STRATEGY', 'strategy_start_date'),
    'strategy_end_date': strategy_config.get('STRATEGY', 'strategy_end_date'),
    'indicators': ['SMA', 'RSI_14', 'bbands', 'macd', 'VWAP', 'ATR_14', 'stoch', 'donchian'],
    'strategy_id': 26,
    'spike_detection': {
        'candle': '1min',
        'lag': 5,
        'z_threshold': 2.5
    }
}
