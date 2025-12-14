import tkinter as tk
from tkinter import ttk

import websocket
import json
import requests
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
from datetime import datetime, timedelta



# Create main window
root = tk.Tk()
root.title("Bitcoin / Tether Price Chart - BTCUSDT Dashboard")
root.geometry("1920x960")

# Function to fetch candlestick data from Binance API
def fetch_candlestick_data(symbol="BTCUSDT", interval="1h", limit=100):
    """
    Fetch candlestick data from Binance API
    interval options: 1m, 5m, 15m, 30m, 1h, 4h, 1d, etc.
    """
    url = f"https://api.binance.com/api/v3/klines"
    params = {
        "symbol": symbol,
        "interval": interval,
        "limit": limit
    }

    try:
        response = requests.get(url, params=params)
        response.raise_for_status()
        data = response.json()

        # Convert to DataFrame
        df = pd.DataFrame(data, columns=[
            'Open Time', 'Open', 'High', 'Low', 'Close', 'Volume',
            'Close Time', 'Quote Asset Volume', 'Number of Trades',
            'Taker Buy Base', 'Taker Buy Quote', 'Ignore'
        ])

        # Convert to numeric and datetime
        df['Open Time'] = pd.to_datetime(df['Open Time'], unit='ms')
        df['Open'] = pd.to_numeric(df['Open'])
        df['High'] = pd.to_numeric(df['High'])
        df['Low'] = pd.to_numeric(df['Low'])
        df['Close'] = pd.to_numeric(df['Close'])
        df['Volume'] = pd.to_numeric(df['Volume'])

        return df
    except requests.exceptions.RequestException as e:
        print(f"Error fetching data: {e}")
        return None

# Function to fetch order book data
def fetch_order_book(symbol="BTCUSDT", limit=10):
    """
    Fetch order book (bids and asks) from Binance API
    """
    url = f"https://api.binance.com/api/v3/depth"
    params = {"symbol": symbol, "limit": limit}

    try:
        response = requests.get(url, params=params)
        response.raise_for_status()
        data = response.json()

        bids = [[float(bid[0]), float(bid[1])] for bid in data['bids']]
        asks = [[float(ask[0]), float(ask[1])] for ask in data['asks']]

        return bids, asks
    except Exception as e:
        print(f"Error fetching order book: {e}")
        return None, None

# Function to display order book
def display_order_book(bids, asks, bids_frame, asks_frame):
    """
    Display bids and asks in the order book frames
    """
    # Clear previous widgets
    for widget in bids_frame.winfo_children():
        widget.destroy()
    for widget in asks_frame.winfo_children():
        widget.destroy()

    if bids is None or asks is None:
        return

    # Display top 10 bids (highest prices first)
    for i, (price, quantity) in enumerate(bids):
        bid_text = f"${price:,.2f}                                     {quantity:.4f}"
        bid_label = tk.Label(bids_frame, text=bid_text, 
                             font=("Arial", 8), bg="#D1FFBD", fg="green")
        bid_label.pack(anchor="w", padx=10, pady=2)

    # Display top 10 asks (lowest prices first)
    for i, (price, quantity) in enumerate(asks):
        ask_text = f"${price:,.2f}                                     {quantity:.4f}"
        ask_label = tk.Label(asks_frame, text=ask_text, 
                             font=("Arial", 8), bg="#D1FFBD", fg="red")
        ask_label.pack(anchor="w", padx=10, pady=2)

# Function to plot candlestick chart
def plot_candlestick(df, canvas_widget):
    """
    Plot candlestick chart and display on Tkinter canvas
    """
    if df is None or df.empty:
        return

    # Clear previous widgets
    for widget in canvas_widget.winfo_children():
        widget.destroy()

    fig = Figure(figsize=(13, 7), dpi=100)
    ax = fig.add_subplot(111)

    # Reset index for proper plotting
    df_reset = df.reset_index(drop=True)

    # Width of candlestick
    width = 0.6
    width2 = 0.1

    # Up color (green), Down color (red)
    up = df_reset[df_reset['Close'] >= df_reset['Open']]
    down = df_reset[df_reset['Close'] < df_reset['Open']]

    # Plot high-low range
    ax.bar(range(len(df_reset)), df_reset['High'] - df_reset['Low'], width=width2,
           bottom=df_reset['Low'], color='black', alpha=0.3)

    # Plot open-close candlesticks (up - green, down - red)
    ax.bar(up.index, up['Close'] - up['Open'], width=width,
           bottom=up['Open'], color='green', alpha=0.8)
    ax.bar(down.index, down['Open'] - down['Close'], width=width,
           bottom=down['Close'], color='red', alpha=0.8)

    ax.set_xlabel('Time', fontsize=10)
    ax.set_ylabel('Price (USDT)', fontsize=10)
    ax.set_title('24H Candlestick Chart', fontsize=14, fontweight='bold')
    ax.grid(True, alpha=0.3)

    # Format x-axis to show time labels
    step = max(len(df_reset)//6, 1)
    time_labels = [df_reset['Open Time'].iloc[i].strftime('%H:%M') 
                   for i in range(0, len(df_reset), step)]
    ax.set_xticks(range(0, len(df_reset), step))
    ax.set_xticklabels(time_labels, rotation=45)

    fig.tight_layout()

    # Embed in Tkinter
    canvas = FigureCanvasTkAgg(fig, master=canvas_widget)
    canvas.draw()
    canvas.get_tk_widget().pack(fill="both", expand=True)

# Create canvas (white background)
canvas = tk.Canvas(root, bg="white", height=100, width=1920)
canvas.pack(pady=0)

# Light-blue content canvas
content_canvas = tk.Canvas(root, bg="#e6f2ff", height=800, width=1920)
content_canvas.pack()

# White panel ON the blue canvas
inner_white_canvas = tk.Canvas(
    content_canvas,
    bg="white",
    height=785,
    width=550,
    highlightthickness=0
)
inner_white_canvas.place(x=10, y=10)


# Style for green title label + white background
style = ttk.Style()

style.theme_use("default")

style.configure("Green.TLabel",
                foreground="green",
                background="white",
                font=("Arial", 24, "bold"))

style.configure("White.TLabel",
                foreground="black",
                background="white",
                font=("Arial", 10))

style.configure("Green2.TLabel",
                foreground="green",
                background="white",
                font=("Arial", 15, "bold"))

style.configure("White2.TLabel",
                foreground="black",
                background="#D1FFBD",
                font=("Arial", 10))

# Current cryptocurrency symbol
current_symbol = tk.StringVar(value="BTCUSDT")

# Text inside inner white canvas (dashboard style)
inner_title = ttk.Label(
    inner_white_canvas,
    text="ORDER BOOK SNAPSHOT",
    style="Green2.TLabel"
)

inner_subtitle = ttk.Label(
    inner_white_canvas,
    text="BIDS\n(Buys - Highest to Lowest Price)",
    style="White.TLabel"
)

inner_subtitle1 = ttk.Label(
    inner_white_canvas,
    text="ASKS\n(Sells - Highest to Lowest Price)",
    style="White.TLabel"
)

inner_white_canvas.create_window(20, 20, anchor="nw", window=inner_title)
inner_white_canvas.create_window(20, 60, anchor="nw", window=inner_subtitle)
inner_white_canvas.create_window(300, 60, anchor="nw", window=inner_subtitle1)

# Labels INSIDE the canvas
title_label = ttk.Label(
    canvas,
    text="BTCUSDT Dashboard",
    style="Green.TLabel"
)

sub_label = ttk.Label(
    canvas,
    text="Last Traded Price",
    style="White.TLabel"
)

sub_label1 = ttk.Label(
    canvas,
    text="Best Bid / Ask & Spread",
    style="White.TLabel"
)

sub_label2 = ttk.Label(
    canvas,
    text="5 Minutes Volume & Ratio",
    style="White.TLabel"
)

sub_label3 = ttk.Label(
    canvas,
    text="1 Hour Volume & Ratio",
    style="White.TLabel"
)

# Light-green panel inside the white panel
green_panel = tk.Canvas(
    inner_white_canvas,
    bg="#D1FFBD",
    height=675,
    width=530,
    highlightthickness=0
)
green_panel.place(x=10, y=100)

# Title inside green panel
green_panel_title = ttk.Label(
    green_panel,
    text="PRICE                                  QUANTITY",
    style="White2.TLabel"
)
green_panel.create_window(10, 10, anchor="nw", window=green_panel_title)

green_panel_title = ttk.Label(
    green_panel,
    text="PRICE                                  QUANTITY",
    style="White2.TLabel"
)
green_panel.create_window(275, 10, anchor="nw", window=green_panel_title)

# Vertical separator line inside green panel
green_panel.create_line(
    265, 40,   # start (x, y)
    265, 660,  # end (x, y)
    fill="green",
    width=1
)

# Create frames for bids and asks
bids_frame = tk.Frame(green_panel, bg="#D1FFBD")
bids_frame.place(x=10, y=40, width=250, height=620)

asks_frame = tk.Frame(green_panel, bg="#D1FFBD")
asks_frame.place(x=275, y=40, width=250, height=620)

# Second white panel beside the first one
inner_white_canvas2 = tk.Canvas(
    content_canvas,
    bg="white",
    height=785,
    width=1330,
    highlightthickness=0
)

# Place it to the right of the first white panel
inner_white_canvas2.place(x=570, y=10)

# Lime-green panel inside the RIGHT white panel
lime_green_panel = tk.Canvas(
    inner_white_canvas2,
    bg="#FFB6C1",   # lime green
    height=70,
    width=1330,
    highlightthickness=0
)

# Position it with padding
lime_green_panel.place(x=0, y=0)

lime_title = ttk.Label(
    lime_green_panel,
    text="24H Candlestick - MERRY CHRISTMAS!",
    foreground="black",
    background="#FFB6C1",
    font=("Arial", 16, "bold")
)

lime_green_panel.create_window(20, 20, anchor="nw", window=lime_title)

# Chart frame to hold the candlestick chart
chart_frame = tk.Frame(inner_white_canvas2, bg="white")
chart_frame.place(x=0, y=75, width=1330, height=710)


# Green line #1
canvas.create_line(350, 70, 350, 90, fill="green", width=1)
canvas.create_line(960, 20, 960, 90, fill="green", width=1)
canvas.create_line(1450, 20, 1450, 90, fill="green", width=1)

# Place labels
canvas.create_window(20, 20, anchor="nw", window=title_label)
canvas.create_window(20, 70, anchor="nw", window=sub_label)
canvas.create_window(370, 70, anchor="nw", window=sub_label1)
canvas.create_window(975, 20, anchor="nw", window=sub_label2)
canvas.create_window(1465, 20, anchor="nw", window=sub_label3)

# Close button beside the dashboard text
def on_close():
    root.quit()

close_button = ttk.Button(canvas, text="Close", command=on_close)
canvas.create_window(375, 25, anchor="nw", window=close_button)

# Cryptocurrency toggle buttons
cryptos = ["BTCUSDT", "ETHUSDT", "SOLUSDT", "BNBUSDT", "ADAUSDT"]

def on_crypto_change(symbol):
    current_symbol.set(symbol)
    on_button_click()

crypto_frame = tk.Frame(canvas, bg="white")
canvas.create_window(550, 25, anchor="nw", window=crypto_frame)

for i, crypto in enumerate(cryptos):
    crypto_btn = ttk.Button(crypto_frame, text=crypto.replace("USDT", ""), 
                            command=lambda s=crypto: on_crypto_change(s),
                            width=8)
    crypto_btn.grid(row=0, column=i, padx=5)

# Button below the canvas
def on_button_click():
    symbol = current_symbol.get()

    # Fetch candlestick data from Binance API
    df = fetch_candlestick_data(symbol=symbol, interval="1h", limit=100)
    if df is not None:
        plot_candlestick(df, chart_frame)
        last_price = df['Close'].iloc[-1]
        sub_label.config(text=f"Last Traded Price: ${last_price:,.2f}")
        # Update title to show current symbol
        title_label.config(text=f"{symbol} Dashboard")
    else:
        sub_label.config(text="Last Traded Price: Failed to fetch data")

    # Fetch and display order book
    bids, asks = fetch_order_book(symbol=symbol, limit=10)
    display_order_book(bids, asks, bids_frame, asks_frame)

    # Calculate and display best bid/ask & spread
    if bids and asks:
        best_bid = bids[0][0]  # Highest bid price
        best_ask = asks[0][0]  # Lowest ask price
        spread = best_ask - best_bid
        spread_pct = (spread / best_bid) * 100
        sub_label1.config(text=f"Bid: ${best_bid:,.2f} | Ask: ${best_ask:,.2f} | Spread: ${spread:,.4f} ({spread_pct:.3f}%)")
    else:
        sub_label1.config(text="Best Bid / Ask & Spread: Failed to fetch data")

    # Fetch and display 5-minute volume & ratio
    df_5m = fetch_candlestick_data(symbol=symbol, interval="5m", limit=1)
    if df_5m is not None and not df_5m.empty:
        volume_5m = df_5m['Volume'].iloc[-1]
        # Calculate buy/sell ratio based on close vs open
        if df_5m['Close'].iloc[-1] >= df_5m['Open'].iloc[-1]:
            ratio = "Bullish"
        else:
            ratio = "Bearish"
        sub_label2.config(text=f"5M Volume: {volume_5m:.2f} | Trend: {ratio}")
    else:
        sub_label2.config(text="5 Minutes Volume & Ratio: Failed to fetch data")

    # Fetch and display 1-hour volume & ratio
    df_1h = fetch_candlestick_data(symbol=symbol, interval="1h", limit=1)
    if df_1h is not None and not df_1h.empty:
        volume_1h = df_1h['Volume'].iloc[-1]
        # Calculate buy/sell ratio based on close vs open
        if df_1h['Close'].iloc[-1] >= df_1h['Open'].iloc[-1]:
            ratio_1h = "Bullish"
        else:
            ratio_1h = "Bearish"
        sub_label3.config(text=f"1H Volume: {volume_1h:.2f} | Trend: {ratio_1h}")
    else:
        sub_label3.config(text="1 Hour Volume & Ratio: Failed to fetch data")

button = ttk.Button(root, text="Fetch Candlestick Chart", command=on_button_click)
button.pack(pady=10)

# Automatically fetch and display chart on startup
root.after(500, on_button_click)

# Run
root.mainloop()
