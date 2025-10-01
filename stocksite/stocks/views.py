from django.shortcuts import render
import pandas as pd
import plotly.graph_objs as go
import yfinance as yf
def index(request):
    ticker = request.GET.get('ticker', 'AAPL')
    stock = yf.Ticker(ticker)
    hist = stock.history(period="10d")
    if hist.empty:
        return render(request, 'stocks/index.html', {'error': 'No data found for ticker', 'ticker': ticker})
    hist.reset_index(inplace=True)
    # Calculate 5-day SMA
    hist['SMA_5'] = hist['Close'].rolling(window=5).mean()
    # Detect volume spike (greater than 150% of average)
    avg_volume = hist['Volume'].mean()
    hist['VolumeSpike'] = hist['Volume'] > 1.5 * avg_volume
    # Basic recommendation based on Close vs SMA
    if hist['Close'].iloc[-1] > hist['SMA_5'].iloc[-1]:
        recommendation = "BUY"
    elif hist['Close'].iloc[-1] < hist['SMA_5'].iloc[-1]:
        recommendation = "SELL"
    else:
        recommendation = "HOLD"
    # Create plotly chart
    trace1 = go.Scatter(x=hist['Date'], y=hist['Close'], mode='lines', name='Close')
    trace2 = go.Scatter(x=hist['Date'], y=hist['SMA_5'], mode='lines', name='SMA 5')
    layout = go.Layout(title=f'{ticker} Price Chart', xaxis={'title': 'Date'}, yaxis={'title': 'Price'})
    fig = go.Figure(data=[trace1, trace2], layout=layout)
    chart_div = fig.to_html(full_html=False)
    context = {
        'ticker': ticker,
        'data': hist.tail(5).to_dict('records'),
        'chart': chart_div,
        'recommendation': recommendation,
    }
    return render(request, 'stocks/index.html', context)
