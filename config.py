"""
config.py — 전략 목록, 자본배분, MIN_NOTIONAL, 수수료 설정 (v7.0)

[v7.0] 5분봉 + 15분봉 전략 전면 제거 — 1시간/4시간봉만 운용
  - 기존 120개 → 50개 (BTC 20 + ETH 20 + XRP 10(1h) + XRP 10(4h))
  - 5m 전략 40개 제거 (성과 불량, 노이즈 과다)
  - 15m 전략 30개 제거 (수익률 대비 거래 빈도 과다)
  - 최소 타임프레임: 1시간봉 (main loop 1h 캔들 동기화)
  - 자본배분 변경 없음 (방향별 15% 유지)

[v6.3.5] BTC 15m 전략 전면 교체 (BTCUSDT_15m_WFA_Report.docx 2026-03-22)
[v6.3.2] 자본배분 방향별 15% 분할
[v6.3] 헤지 모드(Hedge Mode) 전면 적용
[v6.2] XRPUSDT 4시간봉 WFA 전략 10개 추가
[v6.1] XRPUSDT 1시간봉 WFA 전략 10개 추가
"""

# ── 50개 전략 전체 목록 (1h/4h만 운용, 타임프레임 우선 정렬) ──
ALL_STRATEGIES = [
    # === BTC 4h 전략 (10개) ===
    "S16_4h_WILLR_ATR_SIG_MFI",      # Score 29.53, 4h SHORT 1위
    "S17_4h_WILLR_BB_CCI",           # Score 24.03, 4h SHORT 2위
    "L16_4h_VOLUME_VWAP_STDDEV",     # Score 23.02, 4h LONG 1위
    "L17_4h_AROON_VOLUME_ADX_INV",   # Score 23.01, 4h LONG 2위
    "S18_4h_WILLR_BB",               # Score 22.54, 4h SHORT 3위
    "S19_4h_WILLR_BB_ATR_INV",       # Score 22.54, 4h SHORT 4위
    "L18_4h_ATR_SIG_VOLUME_VWAP",    # Score 22.48, 4h LONG 3위
    "S20_4h_ADX_CMF_VOL_INV",        # Score 22.34, 4h SHORT 5위
    "L19_4h_VOLUME_EMA_STACK_ATR_INV", # Score 21.90, 4h LONG 4위
    "L20_4h_VOLUME_EMA_STACK",       # Score 21.90, 4h LONG 5위
    # === BTC 1h 전략 (10개) ===
    "S11_1h_ADX_RSI_WILLR",          # Score 23.27, 1h SHORT 1위
    "L11_1h_SMA_STDDEV_EMA_STACK",   # Score 22.99, 1h LONG 1위
    "S12_1h_ADX_RSI_VOL_INV",        # Score 22.44, 1h SHORT 2위
    "L12_1h_EMA_STDDEV_ADX_INV",     # Score 22.40, 1h LONG 2위
    "L13_1h_PSAR_AROON_MOM",         # Score 22.25, 1h LONG 3위
    "L14_1h_PSAR_AROON_VWAP",        # Score 22.25, 1h LONG 4위
    "L15_1h_PSAR_AROON_ROC",         # Score 22.25, 1h LONG 5위
    "S13_1h_MACD_STDDEV_VOL_INV",    # Score 22.18, 1h SHORT 3위
    "S14_1h_BB_MFI_ADX_INV",         # Score 22.11, 1h SHORT 4위
    "S15_1h_CCI_EMA_STACK",          # Score 20.80, 1h SHORT 5위
    # === ETH 4h 전략 (10개) ===
    "EL16_eth4h_VOLUME_STDDEV_ADX_INV",   # Score 29.73, ETH 4h LONG 1위
    "EL17_eth4h_ICHIMOKU_OBV_VWAP",       # Score 29.12, ETH 4h LONG 2위
    "ES16_eth4h_ICHIMOKU_VWAP",           # Score 29.09, ETH 4h SHORT 1위 (surv=11 최고)
    "ES17_eth4h_ICHIMOKU_VWAP_ATR_INV",   # Score 29.09, ETH 4h SHORT 2위 (surv=11 최고)
    "EL18_eth4h_MACD_VWAP_VOL_INV",       # Score 29.03, ETH 4h LONG 3위
    "EL19_eth4h_ICHIMOKU_VWAP",           # Score 28.13, ETH 4h LONG 4위
    "EL20_eth4h_ICHIMOKU_VWAP_ATR_INV",   # Score 28.13, ETH 4h LONG 5위
    "ES18_eth4h_ICHIMOKU_OBV_VWAP",       # Score 27.14, ETH 4h SHORT 3위
    "ES19_eth4h_PSAR_ADX_INV",            # Score 26.84, ETH 4h SHORT 4위
    "ES20_eth4h_PSAR_ADX_INV_ATR_INV",    # Score 26.84, ETH 4h SHORT 5위
    # === ETH 1h 전략 (10개) ===
    "ES11_eth1h_PSAR_ATR_SIG_AROON",      # Score 24.90, ETH 1h SHORT 1위 (전시리즈 최고)
    "ES12_eth1h_BB_CMF_VOLUME",           # Score 24.58, ETH 1h SHORT 2위
    "ES13_eth1h_PSAR_STDDEV_ATR_INV",     # Score 24.11, ETH 1h SHORT 3위
    "ES14_eth1h_WILLR_ADX_INV_VOL_INV",   # Score 23.95, ETH 1h SHORT 4위
    "ES15_eth1h_PSAR_VOLUME_STDDEV",      # Score 23.84, ETH 1h SHORT 5위
    "EL11_eth1h_SMA_VOLUME_ADX_INV",      # Score 22.77, ETH 1h LONG 1위
    "EL12_eth1h_MACD_ADX_ROC",            # Score 22.62, ETH 1h LONG 2위
    "EL13_eth1h_SMA_STDDEV_ADX_INV",      # Score 22.58, ETH 1h LONG 3위
    "EL14_eth1h_SMA_ATR_SIG_EMA_STACK",   # Score 22.14, ETH 1h LONG 4위
    "EL15_eth1h_OBV_VWAP_ATR_INV",        # Score 21.73, ETH 1h LONG 5위
    # === XRP 1h 전략 (10개) ===
    "XS11_xrp1h_MACD_ADX_AROON",        # Score 32.16, XRP 1h SHORT 1위 (surv=9)
    "XS12_xrp1h_SMA_VWAP_AD",           # Score 30.10, XRP 1h SHORT 2위 (surv=12, XRP 최고)
    "XS13_xrp1h_SMA_AD_EMA_STACK",      # Score 30.07, XRP 1h SHORT 3위 (surv=11)
    "XS14_xrp1h_SMA_ATR_SIG_AD",        # Score 29.98, XRP 1h SHORT 4위
    "XS15_xrp1h_MACD_STDDEV_ATR_INV",   # Score 29.76, XRP 1h SHORT 5위 (surv=10)
    "XL11_xrp1h_PSAR_EMA_STACK_VOL_INV",# Score 26.97, XRP 1h LONG 1위
    "XL12_xrp1h_STOCH_WILLR_ATR_SIG",   # Score 26.29, XRP 1h LONG 2위
    "XL13_xrp1h_STOCH_ATR_SIG",         # Score 26.29, XRP 1h LONG 3위
    "XL14_xrp1h_PSAR_CMF_AROON",        # Score 26.26, XRP 1h LONG 4위
    "XL15_xrp1h_SMA_OBV_ATR_SIG",       # Score 26.18, XRP 1h LONG 5위 (surv=8)
    # === XRP 4h 전략 (10개) ===
    "XS16_xrp4h_RSI_ADX_INV_VOL_INV",   # Score 26.85, XRP 4h SHORT 1위 (최고 스코어)
    "XS17_xrp4h_OBV_AROON_EMA_STACK",   # Score 26.35, XRP 4h SHORT 2위
    "XS18_xrp4h_MOM_EMA_STACK_ATR_INV", # Score 26.24, XRP 4h SHORT 3위
    "XS19_xrp4h_MOM_ROC_EMA_STACK",     # Score 26.24, XRP 4h SHORT 4위
    "XS20_xrp4h_MOM_EMA_STACK",         # Score 26.24, XRP 4h SHORT 5위
    "XL16_xrp4h_ATR_SIG_KELTNER_VOLUME",# Score 26.23, XRP 4h LONG 1위 (RR 20.0)
    "XL17_xrp4h_EMA_OBV_AD",            # Score 25.71, XRP 4h LONG 2위 (surv=7)
    "XL18_xrp4h_ICHIMOKU_VWAP_ADX_INV", # Score 23.91, XRP 4h LONG 3위
    "XL19_xrp4h_ICHIMOKU_VWAP_AD",      # Score 23.73, XRP 4h LONG 4위
    "XL20_xrp4h_EMA_MOM_VOL_INV",       # Score 23.64, XRP 4h LONG 5위
]

# ── 심볼별 최소 명목가치 (거래소 제약 + 여유) ─────────────────
MIN_NOTIONAL = {
    "BTC/USDT": 100.0,
    "ETH/USDT": 20.0,
    "XRP/USDT": 5.0,
}

# ── 방향별 자본 배분 비율 (합계 0.90) ────────────────────────
# [v6.3.2] 방향별 15% 분할: LONG 15% + SHORT 15% = 심볼당 30%, 여유 10%
#   기존: 심볼당 30% → 양방향 동시 진입 시 60% 과다 노출
#   수정: 방향별 15% → 양방향 동시 진입 시 30% (의도대로)
CAPITAL_ALLOCATION = {
    ("BTC/USDT", "long"):  0.15,
    ("BTC/USDT", "short"): 0.15,
    ("ETH/USDT", "long"):  0.15,
    ("ETH/USDT", "short"): 0.15,
    ("XRP/USDT", "long"):  0.15,
    ("XRP/USDT", "short"): 0.15,
}

# ── 수수료율 ─────────────────────────────────────────────────
TAKER_FEE = {
    "BTC/USDT": 0.0005,   # 0.05%
    "ETH/USDT": 0.0005,   # 0.05%
    "XRP/USDT": 0.0005,   # 0.05%
}

# ── Circuit Breaker 파라미터 ──────────────────────────────────
CB_MAX_API_ERRORS     = 5       # 연속 API 오류 임계값
CB_FLASH_CRASH_PCT    = -0.15   # 15분 내 가격 변화율 임계값
CB_FLASH_PAUSE_SEC    = 1800    # 플래시 크래시 후 대기 시간 (30분)
CB_SPREAD_MAX         = 0.002   # 스프레드 임계값 (0.2%)
CB_FUNDING_MAX        = 0.003   # 펀딩비 임계값 (0.3%/8h)
CB_MDD_MULTIPLIER     = 2.0     # 백테스트 MDD 대비 실거래 MDD 배수

# ── 루프 간격 ────────────────────────────────────────────────
LOOP_INTERVAL_SEC = 60
