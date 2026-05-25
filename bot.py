import MetaTrader5 as mt5
import pandas as pd
import ta
import time

# Connexion MT5
mt5.initialize()

symbol = "BTCUSD"
timeframe = mt5.TIMEFRAME_M5
lot = 0.01

while True:

    # Récupération des bougies
    rates = mt5.copy_rates_from_pos(symbol, timeframe, 0, 200)

    df = pd.DataFrame(rates)

    # EMA
    df["ema50"] = ta.trend.ema_indicator(df["close"], window=50)
    df["ema200"] = ta.trend.ema_indicator(df["close"], window=200)

    # RSI
    df["rsi"] = ta.momentum.rsi(df["close"], window=14)

    last = df.iloc[-1]

    # Vérifie positions ouvertes
    positions = mt5.positions_get(symbol=symbol)

    if positions is None or len(positions) == 0:

        tick = mt5.symbol_info_tick(symbol)

        buy_price = tick.ask
        sell_price = tick.bid

        # ACHAT
        if last["ema50"] > last["ema200"] and last["rsi"] > 55:

            request = {
                "action": mt5.TRADE_ACTION_DEAL,
                "symbol": symbol,
                "volume": lot,
                "type": mt5.ORDER_TYPE_BUY,
                "price": buy_price,
                "sl": buy_price - 500,
                "tp": buy_price + 1000,
                "deviation": 20,
                "magic": 123456,
                "comment": "Python Buy Bot",
                "type_time": mt5.ORDER_TIME_GTC,
                "type_filling": mt5.ORDER_FILLING_IOC,
            }

            result = mt5.order_send(request)

            print("BUY :", result)

        # VENTE
        elif last["ema50"] < last["ema200"] and last["rsi"] < 45:

            request = {
                "action": mt5.TRADE_ACTION_DEAL,
                "symbol": symbol,
                "volume": lot,
                "type": mt5.ORDER_TYPE_SELL,
                "price": sell_price,
                "sl": sell_price + 500,
                "tp": sell_price - 1000,
                "deviation": 20,
                "magic": 123456,
                "comment": "Python Sell Bot",
                "type_time": mt5.ORDER_TIME_GTC,
                "type_filling": mt5.ORDER_FILLING_IOC,
            }

            result = mt5.order_send(request)

            print("SELL :", result)

    else:
        print("Position déjà ouverte")

    time.sleep(300)
