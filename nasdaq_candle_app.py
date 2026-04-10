import streamlit as st
import yfinance as yf
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from datetime import datetime, timedelta
import pandas as pd

# 1. 페이지 설정 및 제목 변경
st.set_page_config(page_title="나스닥 주가 분석", layout="wide")
st.title('📊 나스닥 종목 주가 분석')

# 2. 티커 입력
ticker_symbol = st.text_input('나스닥 티커를 입력하세요 (예: NVDA, AAPL, TSLA)', 'NVDA').upper()

if ticker_symbol:
    try:
        # 데이터 수집 (이평선 계산을 위해 넉넉히 최근 100일치 가져옴)
        end_date = datetime.now()
        start_date = end_date - timedelta(days=100)
        
        ticker_data = yf.Ticker(ticker_symbol)
        df = ticker_data.history(start=start_date, end=end_date)
        
        if not df.empty:
            # 이동평균선(MA) 계산
            df['MA5'] = df['Close'].rolling(window=5).mean()
            df['MA20'] = df['Close'].rolling(window=20).mean()
            
            # 마지막 20거래일 데이터만 추출
            df_20 = df.tail(20).copy()
            
            # 날짜를 문자열로 변환 (거래일이 아닌 날의 공백을 제거하기 위함)
            df_20.index = df_20.index.strftime('%Y-%m-%d')
            
            # --- 상단: 캔들차트 + 이평선 + 거래량 (Subplots) ---
            st.subheader(f'1. {ticker_symbol} 주가 및 거래량 차트 (최근 20거래일)')
            
            # 서브플롯 생성 (행 2개, 공유 X축, 높이 비율 3:1)
            fig = make_subplots(rows=2, cols=1, shared_xaxes=True, 
                               vertical_spacing=0.05, 
                               row_heights=[0.7, 0.3])
            
            # 1행: 캔들차트
            fig.add_trace(go.Candlestick(
                x=df_20.index,
                open=df_20['Open'],
                high=df_20['High'],
                low=df_20['Low'],
                close=df_20['Close'],
                name='Candle',
                increasing_line_color='red',
                decreasing_line_color='blue'
            ), row=1, col=1)
            
            # 1행: 5일 이동평균선
            fig.add_trace(go.Scatter(
                x=df_20.index, y=df_20['MA5'], 
                line=dict(color='orange', width=1.5), 
                name='MA5'
            ), row=1, col=1)
            
            # 1행: 20일 이동평균선
            fig.add_trace(go.Scatter(
                x=df_20.index, y=df_20['MA20'], 
                line=dict(color='green', width=1.5), 
                name='MA20'
            ), row=1, col=1)
            
            # 2행: 거래량 (Volume)
            # 가격 상승/하락에 따른 거래량 색상 구분
            colors = ['red' if close >= open else 'blue' 
                      for open, close in zip(df_20['Open'], df_20['Close'])]
            
            fig.add_trace(go.Bar(
                x=df_20.index, y=df_20['Volume'], 
                marker_color=colors,
                name='Volume'
            ), row=2, col=1)
            
            # 레이아웃 설정
            fig.update_layout(
                yaxis_title='주가 (USD)',
                yaxis2_title='거래량',
                xaxis_rangeslider_visible=False,
                template='plotly_white',
                height=750,
                margin=dict(l=20, r=20, t=30, b=20),
                legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
            )
            
            # X축 타입 설정 (카테고리형으로 설정하여 공백 제거)
            fig.update_xaxes(type='category', row=1, col=1)
            fig.update_xaxes(type='category', row=2, col=1)
            
            st.plotly_chart(fig, use_container_width=True)
            
            # --- 하단: 상세 데이터 테이블 ---
            st.subheader(f'2. {ticker_symbol} 상세 데이터 테이블')
            display_df = df_20[['Open', 'High', 'Low', 'Close', 'Volume', 'MA5', 'MA20']].sort_index(ascending=False)
            st.dataframe(display_df, use_container_width=True)
            
        else:
            st.error(f'"{ticker_symbol}" 티커의 데이터를 찾을 수 없습니다.')
            
    except Exception as e:
        st.error(f'오류가 발생했습니다: {e}')
