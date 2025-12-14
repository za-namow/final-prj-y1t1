import tkinter as tk
from tkinter import ttk

import requests
import pandas as pd
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

# =========================
# MAIN WINDOW (ONLY ONE!)
# =========================
root = tk.Tk()
root.title("Bitcoin / Tether Price Chart - BTCUSDT Dashboard")
root.geometry("1920x1080")

# =========================
# STYLES (AFTER root)
# =========================
style = ttk.Style(root)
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

# =========================
# DATA FETCH
# =========================
def fetch_candlestick_data(symbol="BTCUSDT", interval="1h", limit=100):
    url = "https://api.binance.com/api/v3/klines"
    params = {"symbol": symbol, "interval": interval, "limit": limit}

    try:
        r = requests.get(url, params=params, timeout=10)
        r.raise_for_status()
        data = r.json()

        df = pd.DataFrame(data, columns=[
            'Open Time', 'Open', 'High', 'Low', 'Close', 'Volume',
            'Close Time', 'Quote Asset Volume', 'Trades',
            'Taker Buy Base', 'Taker Buy Quote', 'Ignore'
        ])

        df['Open Time'] = pd.to_datetime(df['Open Time'], unit='ms')
        for col in ['Open', 'High', 'Low', 'Close', 'Volume']:
            df[col] = pd.to_numeric(df[col])

        return df

    except Exception as e:
        print("Fetch error:", e)
        return None

# =========================
# PLOT
# =========================
def plot_candlestick(df, frame):
    if df is None or df.empty:
        return

    for widget in frame.winfo_children():
        widget.destroy()

    fig = Figure(figsize=(13, 7), dpi=100)
    ax = fig.add_subplot(111)

    up = df[df['Close'] >= df['Open']]
    down = df[df['Close'] < df['Open']]

    ax.bar(range(len(df)), df['High'] - df['Low'],
           bottom=df['Low'], color='black', alpha=0.3, width=0.1)

    ax.bar(up.index, up['Close'] - up['Open'],
           bottom=up['Open'], color='green', width=0.6)

    ax.bar(down.index, down['Open'] - down['Close'],
           bottom=down['Close'], color='red', width=0.6)

    step = max(len(df)//6, 1)
    ax.set_xticks(range(0, len(df), step))
    ax.set_xticklabels(
        [df['Open Time'].iloc[i].strftime('%H:%M') for i in range(0, len(df), step)],
        rotation=45
    )

    ax.set_title("BTCUSDT 1H Candlestick Chart")
    ax.set_ylabel("Price (USDT)")
    ax.grid(alpha=0.3)

    canvas = FigureCanvasTkAgg(fig, master=frame)
    canvas.draw()
    canvas.get_tk_widget().pack(fill="both", expand=True)

# =========================
# UI LAYOUT (UNCHANGED IDEA)
# =========================
top_canvas = tk.Canvas(root, bg="white", height=190, width=1920)
top_canvas.pack()

content_canvas = tk.Canvas(root, bg="#e6f2ff", height=880, width=1920)
content_canvas.pack()

inner_white_canvas2 = tk.Canvas(content_canvas, bg="white",
                                height=785, width=1330, highlightthickness=0)
inner_white_canvas2.place(x=570, y=10)

lime_panel = tk.Canvas(inner_white_canvas2, bg="#FFB6C1",
                       height=70, width=1330, highlightthickness=0)
lime_panel.place(x=0, y=0)

lime_title = ttk.Label(
    lime_panel,
    text="BTCUSDT 24H Candlestick",
    font=("Arial", 16, "bold"),
    background="#FFB6C1"
)
lime_panel.create_window(20, 20, anchor="nw", window=lime_title)

chart_frame = tk.Frame(inner_white_canvas2, bg="white")
chart_frame.place(x=0, y=75, width=1330, height=710)

sub_label = ttk.Label(top_canvas, text="Last Traded Price", style="White.TLabel")
top_canvas.create_window(20, 70, anchor="nw", window=sub_label)

# =========================
# BUTTON
# =========================
def on_button_click():
    df = fetch_candlestick_data()
    if df is not None:
        plot_candlestick(df, chart_frame)
        sub_label.config(text=f"Last Price: ${df['Close'].iloc[-1]:.2f}")
    else:
        sub_label.config(text="Failed to fetch data")

ttk.Button(root, text="Fetch Candlestick Chart",
           command=on_button_click).pack(pady=10)

root.after(500, on_button_click)
root.mainloop()
