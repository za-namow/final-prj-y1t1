import tkinter as tk
from tkinter import ttk
import websocket
import json
import threading
import time
from datetime import datetime

# ===============================
# WebSocket Handler
# ===============================
class BinanceWebSocket:
    def __init__(self, ui):
        self.ui = ui
        self.running = True

        streams = [
            "btcusdt@ticker",
            "ethusdt@ticker",
            "solusdt@ticker"
        ]

        url = "wss://stream.binance.com:9443/stream?streams=" + "/".join(streams)

        self.ws = websocket.WebSocketApp(
            url,
            on_message=self.on_message
        )

        self.thread = threading.Thread(target=self.ws.run_forever, daemon=True)
        self.thread.start()

    def on_message(self, ws, message):
        if not self.running:
            return

        data = json.loads(message)["data"]
        symbol = data["s"]
        price = float(data["c"])
        change = float(data["P"])

        self.ui.update_price(symbol, price, change)

    def close(self):
        self.running = False
        self.ws.close()


# ===============================
# UI Class
# ===============================
class DashboardUI:
    def __init__(self, root):
        self.root = root
        self.price_labels = {}

        self.build_styles()
        self.build_layout()

    def build_styles(self):
        style = ttk.Style()
        style.theme_use("default")

        style.configure("Header.TLabel",
                        foreground="green",
                        background="white",
                        font=("Arial", 24, "bold"))

        style.configure("Normal.TLabel",
                        foreground="black",
                        background="white",
                        font=("Arial", 11))

        style.configure("PriceUp.TLabel",
                        foreground="green",
                        background="white",
                        font=("Arial", 12, "bold"))

        style.configure("PriceDown.TLabel",
                        foreground="red",
                        background="white",
                        font=("Arial", 12, "bold"))

    def build_layout(self):
        # Header
        self.header = tk.Canvas(self.root, bg="white", height=180)
        self.header.pack(fill="x")

        title = ttk.Label(self.header, text="Crypto Market Dashboard", style="Header.TLabel")
        self.header.create_window(20, 20, anchor="nw", window=title)

        # Ticker area
        x_positions = {"BTCUSDT": 20, "ETHUSDT": 260, "SOLUSDT": 500}

        for symbol in x_positions:
            lbl = ttk.Label(self.header, text=f"{symbol}\n--", style="Normal.TLabel")
            self.header.create_window(x_positions[symbol], 80, anchor="nw", window=lbl)
            self.price_labels[symbol] = lbl

        # Content background
        self.content = tk.Canvas(self.root, bg="#e6f2ff")
        self.content.pack(fill="both", expand=True)

        # Left panel (Order Book placeholder)
        self.left_panel = tk.Canvas(self.content, bg="white", width=500, height=700)
        self.left_panel.place(x=10, y=10)

        ttk.Label(
            self.left_panel,
            text="ORDER BOOK (Top 10)",
            font=("Arial", 14, "bold"),
            background="white"
        ).place(x=20, y=20)

        # Right panel (Chart placeholder)
        self.right_panel = tk.Canvas(self.content, bg="white", width=1300, height=700)
        self.right_panel.place(x=530, y=10)

        self.chart_header = tk.Canvas(
            self.right_panel,
            bg="#C7FF4F",
            height=60,
            width=1300,
            highlightthickness=0
        )
        self.chart_header.place(x=0, y=0)

        ttk.Label(
            self.chart_header,
            text="BTC / ETH / SOL – Live Market View",
            background="#C7FF4F",
            font=("Arial", 16, "bold")
        ).place(x=20, y=15)

    def update_price(self, symbol, price, change):
        style = "PriceUp.TLabel" if change >= 0 else "PriceDown.TLabel"
        arrow = "▲" if change >= 0 else "▼"

        text = f"{symbol}\n${price:,.2f}\n{arrow} {change:.2f}%"
        self.price_labels[symbol].config(text=text, style=style)


# ===============================
# Main App Controller
# ===============================
class CryptoDashboardApp:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("BTC / ETH / SOL Dashboard")
        self.root.geometry("1920x1080")

        self.ui = DashboardUI(self.root)
        self.ws = BinanceWebSocket(self.ui)

        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

    def on_close(self):
        print("Closing WebSocket...")
        self.ws.close()
        self.root.destroy()

    def run(self):
        self.root.mainloop()


# ===============================
# Run Application
# ===============================
if __name__ == "__main__":
    app = CryptoDashboardApp()
    app.run()
