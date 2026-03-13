import streamlit as st
import yfinance as yf
import pandas as pd
import time

# 1. 网页全局设置 (宽屏模式，深色主题需要在运行后的网页右上角设置)
st.set_page_config(page_title="大宗商品实时看板", layout="wide", page_icon="📊")

st.title("📊 ENERGY PRO 国际大宗商品实时行情")
st.markdown("---")

# 2. 核心数据字典 (雅虎财经的全球标准合约代码)
commodities = {
    '布伦特原油 (ICE)': 'BZ=F',
    'WTI 纽约原油': 'CL=F',
    '天然气 (NYMEX)': 'NG=F',
    'COMEX 黄金': 'GC=F',
    'LME 伦铜基准': 'HG=F'
}

# 3. 稳健的数据获取函数
def get_realtime_data(symbol):
    try:
        # 获取最近两天的历史数据，以计算准确的涨跌幅
        ticker = yf.Ticker(symbol)
        hist = ticker.history(period="2d")
        
        if len(hist) >= 2:
            prev_close = hist['Close'].iloc[0]
            current_price = hist['Close'].iloc[1]
        elif len(hist) == 1:
            prev_close = hist['Open'].iloc[0]
            current_price = hist['Close'].iloc[0]
        else:
            return None, None, None
            
        change = current_price - prev_close
        pct_change = (change / prev_close) * 100
        return current_price, change, pct_change
    except Exception as e:
        return None, None, None

# 4. 刷新按钮，防止被接口限流
col_btn, col_time = st.columns([1, 5])
with col_btn:
    if st.button("🔄 手动刷新最新数据"):
        pass # Streamlit 的机制是点击按钮会自动重新从上到下运行代码
with col_time:
    st.caption(f"最后更新时间: {time.strftime('%Y-%m-%d %H:%M:%S')}")

# 5. 动态渲染数据卡片 (UI 界面)
# st.columns 会自动将页面等分成 5 列
cols = st.columns(len(commodities))

for col, (name, symbol) in zip(cols, commodities.items()):
    price, change, pct = get_realtime_data(symbol)
    
    with col:
        if price is not None:
            # st.metric 是专门用来展示核心指标的组件
            # delta_color="inverse" 符合国内看盘习惯：红涨绿跌
            st.metric(
                label=name,
                value=f"{price:.2f}",
                delta=f"{change:+.2f} ({pct:+.2f}%)",
                delta_color="inverse" 
            )
        else:
            st.metric(label=name, value="获取失败", delta="--")

st.markdown("---")
st.caption("数据来源: Yahoo Finance | 底层驱动: Python & Streamlit")