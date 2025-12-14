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
root.geometry("1920x1080")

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

# Function to plot candlestick chart
def plot_candlestick(df, canvas_widget):
    """
    Plot candlestick chart and display on Tkinter canvas
    """
    if df is None or df.empty:
        return
    
    fig = Figure(figsize=(13, 7), dpi=100)
    ax = fig.add_subplot(111)
    
    # Width of candlestick
    width = 0.6
    width2 = 0.1
    
    # Up color (green), Down color (red)
    up = df[df['Close'] >= df['Open']]
    down = df[df['Close'] < df['Open']]
    
    # Plot high-low range
    ax.bar(range(len(df)), df['High'] - df['Low'], width=width2,
           bottom=df['Low'], color='black', alpha=0.3)
    
    # Plot open-close candlesticks (up - green, down - red)
    ax.bar(range(len(up)), up['Close'] - up['Open'], width=width,
           bottom=up['Open'], color='green', alpha=0.8)
    ax.bar(range(len(down)), down['Open'] - down['Close'], width=width,
           bottom=down['Close'], color='red', alpha=0.8)
    
    ax.set_xlabel('Time', fontsize=10)
    ax.set_ylabel('Price (USDT)', fontsize=10)
    ax.set_title('BTCUSDT 1H Candlestick Chart', fontsize=14, fontweight='bold')
    ax.grid(True, alpha=0.3)
    
    # Format x-axis to show time labels
    time_labels = [df['Open Time'].iloc[i].strftime('%H:%M') 
                   for i in range(0, len(df), len(df)//6)]
    ax.set_xticks(range(0, len(df), len(df)//6))
    ax.set_xticklabels(time_labels, rotation=45)
    
    fig.tight_layout()
    
    # Embed in Tkinter
    canvas = FigureCanvasTkAgg(fig, master=canvas_widget)
    canvas.draw()
    canvas.get_tk_widget().pack(fill="both", expand=True)

# Create main window
root = tk.Tk()
root.title("Bitcoin / Tether Price Chart - BTCUSDT Dashboard")
root.geometry("1920x1080")

# Create canvas (white background)
canvas = tk.Canvas(root, bg="white", height=190, width=1920)
canvas.pack(pady=0)

# Light-blue content canvas
content_canvas = tk.Canvas(root, bg="#e6f2ff", height=880, width=1920)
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
    text="BTCUSDT 1H Candlestick - MERRY CHRISTMAS!",
    foreground="black",
    background="#FFB6C1",
    font=("Arial", 16, "bold")
)

lime_green_panel.create_window(20, 20, anchor="nw", window=lime_title)

# Chart frame to hold the candlestick chart
chart_frame = tk.Frame(inner_white_canvas2, bg="white")
chart_frame.place(x=0, y=75, width=1330, height=710)


# Green line #1
canvas.create_line(350, 70, 350, 180, fill="green", width=1)
canvas.create_line(960, 20, 960, 180, fill="green", width=1)
canvas.create_line(1450, 20, 1450, 180, fill="green", width=1)

# Place labels
canvas.create_window(20, 20, anchor="nw", window=title_label)
canvas.create_window(20, 70, anchor="nw", window=sub_label)
canvas.create_window(370, 70, anchor="nw", window=sub_label1)
canvas.create_window(975, 20, anchor="nw", window=sub_label2)
canvas.create_window(1465, 20, anchor="nw", window=sub_label3)

# Button below the canvas
def on_button_click():
    # Fetch candlestick data from Binance API
    df = fetch_candlestick_data(symbol="BTCUSDT", interval="1h", limit=100)
    if df is not None:
        plot_candlestick(df, chart_frame)
        sub_label.config(text=f"Last Price: ${df['Close'].iloc[-1]:.2f}")
    else:
        sub_label.config(text="Failed to fetch data")

button = ttk.Button(root, text="Fetch Candlestick Chart", command=on_button_click)
button.pack(pady=10)

# Automatically fetch and display chart on startup
root.after(500, on_button_click)

# Run
root.mainloop()
