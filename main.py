import os
from datetime import datetime
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import plotly.io as pio
import webbrowser

# Dark template for all plots
pio.templates.default = "plotly_dark"

# Create plots folder
plots_dir = "plots"
os.makedirs(plots_dir, exist_ok=True)

# Timestamp for filenames
timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")

# Load data
stocks_data = pd.read_csv("stocks.csv")
stocks_data['Date'] = pd.to_datetime(stocks_data['Date'])
pivot_data = stocks_data.pivot(index='Date', columns='Ticker', values='Close')

# --- Save function ---
def save_plot(fig, name):
    html_path = os.path.join(plots_dir, f"{name}_{timestamp}.html")
    png_path = os.path.join(plots_dir, f"{name}_{timestamp}.png")
    fig.write_html(html_path)
    fig.write_image(png_path)
    print(f"Saved {name}: {html_path} and {png_path}")
    return html_path

# --- Create all plots ---
fig_ts = go.Figure()
for col in pivot_data.columns:
    fig_ts.add_trace(go.Scatter(x=pivot_data.index, y=pivot_data[col], name=col))
fig_ts.update_layout(title="Time Series of Closing Prices", width=600, height=350)
save_plot(fig_ts, "time_series")

volatility = pivot_data.std().sort_values(ascending=False)
fig_vol = px.bar(volatility, x=volatility.index, y=volatility.values,
                 labels={'y': 'Std Dev', 'x': 'Ticker'}, title="Volatility", width=600, height=350)
save_plot(fig_vol, "volatility")

correlation_matrix = pivot_data.corr()
fig_corr = go.Figure(go.Heatmap(
    z=correlation_matrix,
    x=correlation_matrix.columns,
    y=correlation_matrix.columns,
    colorscale='blues'))
fig_corr.update_layout(title="Correlation Matrix", width=600, height=350)
save_plot(fig_corr, "correlation_matrix")

percentage_change = ((pivot_data.iloc[-1] - pivot_data.iloc[0]) / pivot_data.iloc[0]) * 100
fig_comp = px.bar(percentage_change, x=percentage_change.index, y=percentage_change.values,
                  labels={'y': '% Change', 'x': 'Ticker'}, title="Percentage Change", width=600, height=350)
save_plot(fig_comp, "comparative")

daily_returns = pivot_data.pct_change().dropna()
risk_return_df = pd.DataFrame({'Risk': daily_returns.std(), 'Avg Return': daily_returns.mean()})
fig_risk = go.Figure()
fig_risk.add_trace(go.Scatter(
    x=risk_return_df['Risk'],
    y=risk_return_df['Avg Return'],
    mode='markers+text',
    text=risk_return_df.index,
    textposition='top center',
    marker=dict(size=10)
))
fig_risk.update_layout(title="Risk vs Return", width=1200, height=400)
save_plot(fig_risk, "risk_vs_return")

# --- Responsive tabbed dashboard with side-by-side plots ---
dashboard_path = os.path.join(plots_dir, f"dashboard_{timestamp}.html")
with open(dashboard_path, "w", encoding="utf-8") as f:
    f.write("""
<html>
<head>
<title>Stock Market Analysis</title>
<script src="https://cdn.plot.ly/plotly-latest.min.js"></script>
<style>
body {{ background-color: #111; color: #fff; font-family: Arial, sans-serif; margin:0; padding:0; }}
h1 {{ text-align: center; margin-top: 20px; }}
.tab {{ overflow: hidden; border-bottom: 1px solid #444; background-color: #222; }}
.tab button {{ background-color: inherit; float: left; border: none; outline: none; cursor: pointer; padding: 14px 16px; transition: 0.3s; color: #fff; }}
.tab button:hover {{ background-color: #333; }}
.tab button.active {{ background-color: #555; }}
.tabcontent {{ display: none; padding: 20px; }}
.row {{ display: flex; flex-wrap: wrap; gap: 10px; }}
.column {{ flex: 48%; }}
</style>
</head>
<body>
<h1>Stock Market Analysis</h1>
<div class="tab">
  <button class="tablinks" onclick="openTab(event, 'TimeVol')" id="defaultOpen">Time & Volatility</button>
  <button class="tablinks" onclick="openTab(event, 'CorrComp')">Correlation & Comparative</button>
  <button class="tablinks" onclick="openTab(event, 'Risk')">Risk vs Return</button>
</div>

<div id="TimeVol" class="tabcontent">
  <div class="row">
    <div class="column">{ts}</div>
    <div class="column">{vol}</div>
  </div>
</div>

<div id="CorrComp" class="tabcontent">
  <div class="row">
    <div class="column">{corr}</div>
    <div class="column">{comp}</div>
  </div>
</div>

<div id="Risk" class="tabcontent">{risk}</div>

<script>
function openTab(evt, tabName) {{
  var i, tabcontent, tablinks;
  tabcontent = document.getElementsByClassName("tabcontent");
  for (i = 0; i < tabcontent.length; i++) {{
    tabcontent[i].style.display = "none";
  }}
  tablinks = document.getElementsByClassName("tablinks");
  for (i = 0; i < tablinks.length; i++) {{
    tablinks[i].className = tablinks[i].className.replace(" active", "");
  }}
  document.getElementById(tabName).style.display = "block";
  evt.currentTarget.className += " active";
}}
document.getElementById("defaultOpen").click();
</script>
</body>
</html>
""".format(
        ts=fig_ts.to_html(full_html=False, include_plotlyjs='cdn'),
        vol=fig_vol.to_html(full_html=False, include_plotlyjs=False),
        corr=fig_corr.to_html(full_html=False, include_plotlyjs=False),
        comp=fig_comp.to_html(full_html=False, include_plotlyjs=False),
        risk=fig_risk.to_html(full_html=False, include_plotlyjs=False)
    ))

print(f"Dashboard saved at {dashboard_path}")
webbrowser.open(f"file://{os.path.abspath(dashboard_path)}")
