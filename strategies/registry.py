"""
strategies/registry.py — WFA OOS 백테스트 검증 전략 레지스트리 (v7.0)

[v7.0] 5분봉 + 15분봉 전략 전면 제거 — 1시간/4시간봉만 운용
  - 기존 120개 → 60개 (BTC 20 + ETH 20 + XRP 20)
  - 5m 전략 30개 제거 (성과 불량, 5분 노이즈 과다)
  - 15m 전략 30개 제거 (수익률 대비 거래 빈도 과다)
  - 최소 타임프레임: 1시간봉

[v6.3] BTCUSDT 15분봉 WFA 전략 전면 교체
[v6.2] XRPUSDT 4시간봉 WFA 전략 10개 추가
[v6.1] XRPUSDT 1시간봉 WFA 전략 10개 추가

TP/SL 타입:
  tp_type: "fixed" (고정 %)
  tp_mult: TP 비율 (소수), sl_mult: SL 비율 (소수)

레버리지:
  1h:  이론 = 1/(SL%+0.5%), 권장 = 이론×80% (상한 20x, min_calmar≥1.5시 +2)
  4h:  이론 = 1/(SL%+0.5%), 권장 = 이론×80% (상한 20x)
"""

STRATEGY_REGISTRY = {
    # ═══════════════════════════════════════════════════════════
    # LONG 전략 — 상위 5개 (Score 순)
    # ═══════════════════════════════════════════════════════════
    # SHORT 전략 — 상위 5개 (Score 순)
    # ═══════════════════════════════════════════════════════════
    # 5분봉 LONG 전략 — 상위 5개 (BTCUSDT_5m_WFA_Report.docx)
    # ═══════════════════════════════════════════════════════════
    # 5분봉 SHORT 전략 — 상위 5개 (BTCUSDT_5m_WFA_Report.docx)
    # ═══════════════════════════════════════════════════════════
    # 1시간봉 LONG 전략 — 상위 5개 (BTCUSDT_1h_WFA_Report.docx)
    # 황금기준: surv≥6, avg_calmar≥2, min_calmar≥0.5
    # 레버리지: 이론 = 1/(SL%+MMR0.5%), 권장 = 이론×80% (상한20x, min_calmar≥1.5→+2)
    # ═══════════════════════════════════════════════════════════

    # 1h LONG #1 — Score 22.99 | 전체 1위 LONG, 7윈도우 생존
    # 진입: SMA10>SMA20 AND STD↑&Close>SMA(20) AND EMA5>EMA26>EMA50
    # 해석: SMA 추세 + 변동성 팽창 + EMA 정배열 3중 확인
    "L11_1h_SMA_STDDEV_EMA_STACK": {
        "id":             "L11_1h_SMA_STDDEV_EMA_STACK",
        "symbol":         "BTC/USDT",
        "timeframe":      "1h",
        "direction":      "long",
        "entry_fn":       "entry_long_1h_sma_stddev_ema_stack",
        "score":          22.99,
        "survived_windows": 7,
        "avg_calmar":     5.2555,
        "min_calmar":     2.3858,
        "leverage":       20,       # 이론: 1/(0.01+0.005)=66.7x, 권장: 53x→상한20x+2(min≥1.5)→20x
        "max_leverage":   66,       # 이론: floor(1/(0.01+0.005))=66
        "tp_type":        "fixed",
        "tp_mult":        0.06,      # TP 6.0%
        "sl_mult":        0.01,      # SL 1.0%
        "base_mdd":       0.01,
        "max_hold_bars":  24,        # 24봉 (1일)
    },

    # 1h LONG #2 — Score 22.40 | 8윈도우 생존, 횡보장 추세 추종
    # 진입: EMA12>EMA26 AND STD↑&Close>SMA(20)
    # 필터: ADX(14)≤25 (횡보장에서만)
    "L12_1h_EMA_STDDEV_ADX_INV": {
        "id":             "L12_1h_EMA_STDDEV_ADX_INV",
        "symbol":         "BTC/USDT",
        "timeframe":      "1h",
        "direction":      "long",
        "entry_fn":       "entry_long_1h_ema_stddev_adx_inv",
        "score":          22.40,
        "survived_windows": 8,
        "avg_calmar":     3.7613,
        "min_calmar":     1.6143,
        "leverage":       14,       # 이론: 1/(0.06+0.005)=15.4x, 권장: 12+2(min≥1.5)=14x
        "max_leverage":   15,       # 이론: floor(1/(0.06+0.005))=15
        "tp_type":        "fixed",
        "tp_mult":        0.08,      # TP 8.0%
        "sl_mult":        0.06,      # SL 6.0%
        "base_mdd":       0.06,
        "max_hold_bars":  48,        # 48봉 (2일)
    },

    # 1h LONG #3 — Score 22.25 | 8윈도우 생존, 모멘텀 확인
    # 진입: SAR↑(0.02,0.2) AND AroonUp(25)>70 AND MOM(10)>0
    "L13_1h_PSAR_AROON_MOM": {
        "id":             "L13_1h_PSAR_AROON_MOM",
        "symbol":         "BTC/USDT",
        "timeframe":      "1h",
        "direction":      "long",
        "entry_fn":       "entry_long_1h_psar_aroon_mom",
        "score":          22.25,
        "survived_windows": 8,
        "avg_calmar":     3.1990,
        "min_calmar":     1.6041,
        "leverage":       20,       # 이론: 1/(0.03+0.005)=28.6x, 권장: 22+2→상한20x
        "max_leverage":   28,       # 이론: floor(1/(0.03+0.005))=28
        "tp_type":        "fixed",
        "tp_mult":        0.06,      # TP 6.0%
        "sl_mult":        0.03,      # SL 3.0%
        "base_mdd":       0.03,
        "max_hold_bars":  48,        # 48봉 (2일)
    },

    # 1h LONG #4 — Score 22.25 | #3과 동점, VWAP 확인
    # 진입: SAR↑(0.02,0.2) AND AroonUp(25)>70 AND Close>VWAP(20)
    "L14_1h_PSAR_AROON_VWAP": {
        "id":             "L14_1h_PSAR_AROON_VWAP",
        "symbol":         "BTC/USDT",
        "timeframe":      "1h",
        "direction":      "long",
        "entry_fn":       "entry_long_1h_psar_aroon_vwap",
        "score":          22.25,
        "survived_windows": 8,
        "avg_calmar":     3.1990,
        "min_calmar":     1.6041,
        "leverage":       20,       # 이론: 28.6x, 권장: 22+2→상한20x
        "max_leverage":   28,       # 이론: floor(1/(0.03+0.005))=28
        "tp_type":        "fixed",
        "tp_mult":        0.06,      # TP 6.0%
        "sl_mult":        0.03,      # SL 3.0%
        "base_mdd":       0.03,
        "max_hold_bars":  48,        # 48봉 (2일)
    },

    # 1h LONG #5 — Score 22.25 | #3/#4와 동점, ROC 확인
    # 진입: SAR↑(0.02,0.2) AND AroonUp(25)>70 AND ROC(10)>0%
    "L15_1h_PSAR_AROON_ROC": {
        "id":             "L15_1h_PSAR_AROON_ROC",
        "symbol":         "BTC/USDT",
        "timeframe":      "1h",
        "direction":      "long",
        "entry_fn":       "entry_long_1h_psar_aroon_roc",
        "score":          22.25,
        "survived_windows": 8,
        "avg_calmar":     3.1990,
        "min_calmar":     1.6041,
        "leverage":       20,       # 이론: 28.6x, 권장: 22+2→상한20x
        "max_leverage":   28,       # 이론: floor(1/(0.03+0.005))=28
        "tp_type":        "fixed",
        "tp_mult":        0.06,      # TP 6.0%
        "sl_mult":        0.03,      # SL 3.0%
        "base_mdd":       0.03,
        "max_hold_bars":  48,        # 48봉 (2일)
    },

    # ═══════════════════════════════════════════════════════════
    # 1시간봉 SHORT 전략 — 상위 5개 (BTCUSDT_1h_WFA_Report.docx)
    # ═══════════════════════════════════════════════════════════

    # 1h SHORT #1 — Score 23.27 | 전체 최고 스코어, 9윈도우 생존
    # 진입: RSI(14)>70 AND WR(14)>-20
    # 필터: ADX(14)>25 (강추세에서만)
    "S11_1h_ADX_RSI_WILLR": {
        "id":             "S11_1h_ADX_RSI_WILLR",
        "symbol":         "BTC/USDT",
        "timeframe":      "1h",
        "direction":      "short",
        "entry_fn":       "entry_short_1h_adx_rsi_willr",
        "score":          23.27,
        "survived_windows": 9,
        "avg_calmar":     16.0208,
        "min_calmar":     0.8108,
        "leverage":       17,       # 이론: 1/(0.04+0.005)=22.2x, 권장: 17x (min<1.5→완화 없음)
        "max_leverage":   22,       # 이론: floor(1/(0.04+0.005))=22
        "tp_type":        "fixed",
        "tp_mult":        0.06,      # TP 6.0%
        "sl_mult":        0.04,      # SL 4.0%
        "base_mdd":       0.04,
        "max_hold_bars":  48,        # 48봉 (2일)
    },

    # 1h SHORT #2 — Score 22.44 | avg_calmar 22.77 (극고 수익)
    # 진입: RSI(14)>70
    # 필터: ADX(14)>25 AND Vol≤SMA(20)*1.5
    "S12_1h_ADX_RSI_VOL_INV": {
        "id":             "S12_1h_ADX_RSI_VOL_INV",
        "symbol":         "BTC/USDT",
        "timeframe":      "1h",
        "direction":      "short",
        "entry_fn":       "entry_short_1h_adx_rsi_vol_inv",
        "score":          22.44,
        "survived_windows": 8,
        "avg_calmar":     22.7672,
        "min_calmar":     1.0915,
        "leverage":       17,       # 이론: 22.2x, 권장: 17x (min<1.5)
        "max_leverage":   22,       # 이론: floor(1/(0.04+0.005))=22
        "tp_type":        "fixed",
        "tp_mult":        0.05,      # TP 5.0%
        "sl_mult":        0.04,      # SL 4.0%
        "base_mdd":       0.04,
        "max_hold_bars":  48,        # 48봉 (2일)
    },

    # 1h SHORT #3 — Score 22.18 | 최고 안정성 (min_calmar 2.70)
    # 진입: MACD<Sig(12,26,9) AND STD↑&Close<SMA(20)
    # 필터: Vol≤SMA(20)*1.5
    "S13_1h_MACD_STDDEV_VOL_INV": {
        "id":             "S13_1h_MACD_STDDEV_VOL_INV",
        "symbol":         "BTC/USDT",
        "timeframe":      "1h",
        "direction":      "short",
        "entry_fn":       "entry_short_1h_macd_stddev_vol_inv",
        "score":          22.18,
        "survived_windows": 6,
        "avg_calmar":     6.8640,
        "min_calmar":     2.7046,
        "leverage":       20,       # 이론: 1/(0.025+0.005)=33.3x, 권장: 26+2→상한20x
        "max_leverage":   33,       # 이론: floor(1/(0.025+0.005))=33
        "tp_type":        "fixed",
        "tp_mult":        0.05,      # TP 5.0%
        "sl_mult":        0.025,     # SL 2.5%
        "base_mdd":       0.025,
        "max_hold_bars":  48,        # 48봉 (2일)
    },

    # 1h SHORT #4 — Score 22.11 | 최고 min_calmar 2.82, 고RR
    # 진입: Close>BB_hi(20,2) AND MFI(14)>80
    # 필터: ADX(14)≤25 (횡보장)
    "S14_1h_BB_MFI_ADX_INV": {
        "id":             "S14_1h_BB_MFI_ADX_INV",
        "symbol":         "BTC/USDT",
        "timeframe":      "1h",
        "direction":      "short",
        "entry_fn":       "entry_short_1h_bb_mfi_adx_inv",
        "score":          22.11,
        "survived_windows": 6,
        "avg_calmar":     4.1547,
        "min_calmar":     2.8221,
        "leverage":       20,       # 이론: 1/(0.01+0.005)=66.7x, 권장: 53+2→상한20x
        "max_leverage":   66,       # 이론: floor(1/(0.01+0.005))=66
        "tp_type":        "fixed",
        "tp_mult":        0.12,      # TP 12.0%
        "sl_mult":        0.01,      # SL 1.0%
        "base_mdd":       0.01,
        "max_hold_bars":  48,        # 48봉 (2일)
    },

    # 1h SHORT #5 — Score 20.80 | EMA 역배열 + CCI 과매수
    # 진입: CCI(20)>+100 AND EMA5<EMA26<EMA50
    "S15_1h_CCI_EMA_STACK": {
        "id":             "S15_1h_CCI_EMA_STACK",
        "symbol":         "BTC/USDT",
        "timeframe":      "1h",
        "direction":      "short",
        "entry_fn":       "entry_short_1h_cci_ema_stack",
        "score":          20.80,
        "survived_windows": 7,
        "avg_calmar":     8.6982,
        "min_calmar":     1.5108,
        "leverage":       20,       # 이론: 1/(0.015+0.005)=50x, 권장: 40+2→상한20x
        "max_leverage":   50,       # 이론: floor(1/(0.015+0.005))=50
        "tp_type":        "fixed",
        "tp_mult":        0.02,      # TP 2.0%
        "sl_mult":        0.015,     # SL 1.5%
        "base_mdd":       0.015,
        "max_hold_bars":  48,        # 48봉 (2일)
    },

    # ═══════════════════════════════════════════════════════════
    # 4시간봉 LONG 전략 — 상위 5개 (BTCUSDT_4h_WFA_Report.docx)
    # 황금기준: surv≥6, avg_calmar≥2, min_calmar≥0.5
    # 4h 특성: 1,894개 중 443개(23.4%) 통과 — 전 TF 최고 강건성
    # 레버리지: 이론 = 1/(SL%+MMR0.5%), 권장 = 이론×80% (상한20x)
    # ═══════════════════════════════════════════════════════════

    # 4h LONG #1 — Score 23.02 | 거래량+VWAP+변동성 3중 확인
    # 진입: Close>VWAP(20) AND STD↑&Close>SMA(20) AND Vol>SMA(20)*1.5
    "L16_4h_VOLUME_VWAP_STDDEV": {
        "id":             "L16_4h_VOLUME_VWAP_STDDEV",
        "symbol":         "BTC/USDT",
        "timeframe":      "4h",
        "direction":      "long",
        "entry_fn":       "entry_long_4h_volume_vwap_stddev",
        "score":          23.02,
        "survived_windows": 7,
        "avg_calmar":     5.303,
        "min_calmar":     2.393,
        "leverage":       20,       # 이론: 1/(0.01+0.005)=66.7x, 권장: →상한20x
        "max_leverage":   66,       # 이론: floor(1/(0.01+0.005))=66
        "tp_type":        "fixed",
        "tp_mult":        0.12,      # TP 12.0%
        "sl_mult":        0.01,      # SL 1.0%
        "base_mdd":       0.01,
        "max_hold_bars":  48,        # 48봉 (8일)
    },

    # 4h LONG #2 — Score 23.01 | 10윈도우 생존 (최다), 횡보장 돌파
    # 진입: AroonUp(25)>70 AND Vol>SMA(20)*1.5
    # 필터: ADX(14)≤25
    "L17_4h_AROON_VOLUME_ADX_INV": {
        "id":             "L17_4h_AROON_VOLUME_ADX_INV",
        "symbol":         "BTC/USDT",
        "timeframe":      "4h",
        "direction":      "long",
        "entry_fn":       "entry_long_4h_aroon_volume_adx_inv",
        "score":          23.01,
        "survived_windows": 10,
        "avg_calmar":     3.455,
        "min_calmar":     0.506,
        "leverage":       17,       # 이론: 1/(0.04+0.005)=22.2x, 권장: 17x
        "max_leverage":   22,       # 이론: floor(1/(0.04+0.005))=22
        "tp_type":        "fixed",
        "tp_mult":        0.12,      # TP 12.0%
        "sl_mult":        0.04,      # SL 4.0%
        "base_mdd":       0.04,
        "max_hold_bars":  12,        # 12봉 (2일)
    },

    # 4h LONG #3 — Score 22.48 | 최고 안정성 min_calmar 2.938
    # 진입: Close>VWAP(20) AND ATR>ATR_SMA(20) AND Vol>SMA(20)*1.5
    "L18_4h_ATR_SIG_VOLUME_VWAP": {
        "id":             "L18_4h_ATR_SIG_VOLUME_VWAP",
        "symbol":         "BTC/USDT",
        "timeframe":      "4h",
        "direction":      "long",
        "entry_fn":       "entry_long_4h_atr_sig_volume_vwap",
        "score":          22.48,
        "survived_windows": 6,
        "avg_calmar":     4.291,
        "min_calmar":     2.938,
        "leverage":       20,       # 이론: 1/(0.03+0.005)=28.6x, 권장: →상한20x
        "max_leverage":   28,       # 이론: floor(1/(0.03+0.005))=28
        "tp_type":        "fixed",
        "tp_mult":        0.05,      # TP 5.0%
        "sl_mult":        0.03,      # SL 3.0%
        "base_mdd":       0.03,
        "max_hold_bars":  24,        # 24봉 (4일)
    },

    # 4h LONG #4 — Score 21.90 | 9윈도우, EMA 정배열+거래량+ATR 저변동
    # 진입: EMA5>EMA26>EMA50 AND Vol>SMA(20)*1.5
    # 필터: ATR(14)≤ATR_SMA(20)
    "L19_4h_VOLUME_EMA_STACK_ATR_INV": {
        "id":             "L19_4h_VOLUME_EMA_STACK_ATR_INV",
        "symbol":         "BTC/USDT",
        "timeframe":      "4h",
        "direction":      "long",
        "entry_fn":       "entry_long_4h_volume_ema_stack_atr_inv",
        "score":          21.90,
        "survived_windows": 9,
        "avg_calmar":     2.439,
        "min_calmar":     0.887,
        "leverage":       20,       # 이론: 1/(0.015+0.005)=50x, 권장: →상한20x
        "max_leverage":   50,       # 이론: floor(1/(0.015+0.005))=50
        "tp_type":        "fixed",
        "tp_mult":        0.10,      # TP 10.0%
        "sl_mult":        0.015,     # SL 1.5%
        "base_mdd":       0.015,
        "max_hold_bars":  12,        # 12봉 (2일)
    },

    # 4h LONG #5 — Score 21.90 | #4 ATR 필터 없는 버전, 동일 성능
    # 진입: EMA5>EMA26>EMA50 AND Vol>SMA(20)*1.5
    "L20_4h_VOLUME_EMA_STACK": {
        "id":             "L20_4h_VOLUME_EMA_STACK",
        "symbol":         "BTC/USDT",
        "timeframe":      "4h",
        "direction":      "long",
        "entry_fn":       "entry_long_4h_volume_ema_stack",
        "score":          21.90,
        "survived_windows": 9,
        "avg_calmar":     2.439,
        "min_calmar":     0.887,
        "leverage":       20,       # 이론: 50x, 권장: →상한20x
        "max_leverage":   50,       # 이론: floor(1/(0.015+0.005))=50
        "tp_type":        "fixed",
        "tp_mult":        0.10,      # TP 10.0%
        "sl_mult":        0.015,     # SL 1.5%
        "base_mdd":       0.015,
        "max_hold_bars":  12,        # 12봉 (2일)
    },

    # ═══════════════════════════════════════════════════════════
    # 4시간봉 SHORT 전략 — 상위 5개 (BTCUSDT_4h_WFA_Report.docx)
    # ═══════════════════════════════════════════════════════════

    # 4h SHORT #1 — Score 29.53 | 전체 최고 스코어, min_calmar 5.005
    # 진입: WR(14)>-20 AND ATR>ATR_SMA(20) AND MFI(14)>80
    "S16_4h_WILLR_ATR_SIG_MFI": {
        "id":             "S16_4h_WILLR_ATR_SIG_MFI",
        "symbol":         "BTC/USDT",
        "timeframe":      "4h",
        "direction":      "short",
        "entry_fn":       "entry_short_4h_willr_atr_sig_mfi",
        "score":          29.53,
        "survived_windows": 6,
        "avg_calmar":     11.338,
        "min_calmar":     5.005,
        "leverage":       20,       # 이론: 1/(0.005+0.005)=100x, 권장: →상한20x
        "max_leverage":   100,      # 이론: floor(1/(0.005+0.005))=100
        "tp_type":        "fixed",
        "tp_mult":        0.12,      # TP 12.0%
        "sl_mult":        0.005,     # SL 0.5%
        "base_mdd":       0.005,
        "max_hold_bars":  48,        # 48봉 (8일)
    },

    # 4h SHORT #2 — Score 24.03 | 9윈도우, WR+BB+CCI 3중 과매수
    # 진입: WR(14)>-20 AND Close>BB_hi(20,2) AND CCI(20)>+100
    "S17_4h_WILLR_BB_CCI": {
        "id":             "S17_4h_WILLR_BB_CCI",
        "symbol":         "BTC/USDT",
        "timeframe":      "4h",
        "direction":      "short",
        "entry_fn":       "entry_short_4h_willr_bb_cci",
        "score":          24.03,
        "survived_windows": 9,
        "avg_calmar":     23.314,
        "min_calmar":     0.947,
        "leverage":       14,       # 이론: 1/(0.05+0.005)=18.2x, 권장: 14x
        "max_leverage":   18,       # 이론: floor(1/(0.05+0.005))=18
        "tp_type":        "fixed",
        "tp_mult":        0.08,      # TP 8.0%
        "sl_mult":        0.05,      # SL 5.0%
        "base_mdd":       0.05,
        "max_hold_bars":  24,        # 24봉 (4일)
    },

    # 4h SHORT #3 — Score 22.54 | 9윈도우, 단순 WR+BB 2지표
    # 진입: WR(14)>-20 AND Close>BB_hi(20,2)
    "S18_4h_WILLR_BB": {
        "id":             "S18_4h_WILLR_BB",
        "symbol":         "BTC/USDT",
        "timeframe":      "4h",
        "direction":      "short",
        "entry_fn":       "entry_short_4h_willr_bb",
        "score":          22.54,
        "survived_windows": 9,
        "avg_calmar":     3.154,
        "min_calmar":     1.040,
        "leverage":       20,       # 이론: 1/(0.025+0.005)=33.3x, 권장: →상한20x
        "max_leverage":   33,       # 이론: floor(1/(0.025+0.005))=33
        "tp_type":        "fixed",
        "tp_mult":        0.08,      # TP 8.0%
        "sl_mult":        0.025,     # SL 2.5%
        "base_mdd":       0.025,
        "max_hold_bars":  24,        # 24봉 (4일)
    },

    # 4h SHORT #4 — Score 22.54 | #3 ATR 필터 추가 (저변동 진입)
    # 진입: WR(14)>-20 AND Close>BB_hi(20,2)
    # 필터: ATR(14)≤ATR_SMA(20)
    "S19_4h_WILLR_BB_ATR_INV": {
        "id":             "S19_4h_WILLR_BB_ATR_INV",
        "symbol":         "BTC/USDT",
        "timeframe":      "4h",
        "direction":      "short",
        "entry_fn":       "entry_short_4h_willr_bb_atr_inv",
        "score":          22.54,
        "survived_windows": 9,
        "avg_calmar":     3.154,
        "min_calmar":     1.040,
        "leverage":       20,       # 이론: 33.3x, 권장: →상한20x
        "max_leverage":   33,       # 이론: floor(1/(0.025+0.005))=33
        "tp_type":        "fixed",
        "tp_mult":        0.08,      # TP 8.0%
        "sl_mult":        0.025,     # SL 2.5%
        "base_mdd":       0.025,
        "max_hold_bars":  24,        # 24봉 (4일)
    },

    # 4h SHORT #5 — Score 22.34 | 최고 min_calmar 2.803, CMF 자금흐름
    # 진입: ADX(14)>25 AND CMF(20)<-0.1 AND Vol≤SMA(20)*1.5
    "S20_4h_ADX_CMF_VOL_INV": {
        "id":             "S20_4h_ADX_CMF_VOL_INV",
        "symbol":         "BTC/USDT",
        "timeframe":      "4h",
        "direction":      "short",
        "entry_fn":       "entry_short_4h_adx_cmf_vol_inv",
        "score":          22.34,
        "survived_windows": 6,
        "avg_calmar":     5.924,
        "min_calmar":     2.803,
        "leverage":       16,       # 이론: 1/(0.05+0.005)=18.2x, 권장: 14+2(min≥1.5)=16x
        "max_leverage":   18,       # 이론: floor(1/(0.05+0.005))=18
        "tp_type":        "fixed",
        "tp_mult":        0.06,      # TP 6.0%
        "sl_mult":        0.05,      # SL 5.0%
        "base_mdd":       0.05,
        "max_hold_bars":  24,        # 24봉 (4일)
    },

    # ═══════════════════════════════════════════════════════════
    # ETHUSDT 5분봉 LONG 전략 — 상위 5개 (ETHUSDT_5m_WFA_Report.docx)
    # 742개 전략, 완화기준(surv≥4, avg≥1.5, min≥0.4) 102개(13.7%)
    # 레버리지: 이론=1/(SL%+0.5%), 권장=이론×80% (상한20x, SL<1% 슬리피지 감안)
    # ═══════════════════════════════════════════════════════════
    # ETHUSDT 5분봉 SHORT 전략 — 상위 5개 (ETHUSDT_5m_WFA_Report.docx)
    # ═══════════════════════════════════════════════════════════
    # ETHUSDT 15분봉 LONG 전략 — 상위 5개 (ETHUSDT_15m_WFA_Report.docx)
    # 3,239개 전략, IQR×3 제거 후 447개 → Score 상위 5개 선별
    # 레버리지: 이론=1/(SL%+0.5%), 권장=이론×80% (상한20x, min_calmar≥1.0→×1.05)
    # ═══════════════════════════════════════════════════════════
    # ETHUSDT 15분봉 SHORT 전략 — 상위 5개 (ETHUSDT_15m_WFA_Report.docx)
    # ═══════════════════════════════════════════════════════════
    # ETHUSDT 1시간봉 LONG 전략 — 상위 5개 (ETHUSDT_1h_WFA_Report.docx)
    # 3,231개 전략, IQR×3 제거 후 1,216개 → Score 상위 5개씩 선별
    # 레버리지: 이론=1/(SL%+0.5%), 권장=이론×80% (상한20x, min_calmar≥1.0→×1.05)
    # ═══════════════════════════════════════════════════════════

    # ETH 1h LONG #1 — Score 22.77 | survived=8, SMA 추세+거래량 확장+횡보 역발상
    # 진입: SMA10>SMA20 | 필터: Vol>SMA(20)*1.5 AND ADX(14)≤25
    "EL11_eth1h_SMA_VOLUME_ADX_INV": {
        "id":             "EL11_eth1h_SMA_VOLUME_ADX_INV",
        "symbol":         "ETH/USDT",
        "timeframe":      "1h",
        "direction":      "long",
        "entry_fn":       "entry_long_eth1h_sma_volume_adx_inv",
        "score":          22.77,
        "survived_windows": 8,
        "avg_calmar":     3.0141,
        "min_calmar":     1.7940,
        "leverage":       20,       # 이론: 1/(0.01+0.005)=66.7x, safe=53.3x, ×1.05→상한20x
        "max_leverage":   66,       # 이론: floor(1/(0.01+0.005))=66
        "tp_type":        "fixed",
        "tp_mult":        0.12,      # TP 12.0%
        "sl_mult":        0.01,      # SL 1.0%
        "base_mdd":       0.01,
        "max_hold_bars":  24,        # 24봉 (24시간)
    },

    # ETH 1h LONG #2 — Score 22.62 | survived=9 시리즈 최고, MACD+ADX+ROC 3중 모멘텀
    # 진입: MACD>Sig(12,26,9) AND ROC(10)>0% | 필터: ADX(14)>25
    "EL12_eth1h_MACD_ADX_ROC": {
        "id":             "EL12_eth1h_MACD_ADX_ROC",
        "symbol":         "ETH/USDT",
        "timeframe":      "1h",
        "direction":      "long",
        "entry_fn":       "entry_long_eth1h_macd_adx_roc",
        "score":          22.62,
        "survived_windows": 9,
        "avg_calmar":     2.6447,
        "min_calmar":     1.1097,
        "leverage":       20,       # 이론: 1/(0.03+0.005)=28.6x, safe=22.9x, ×1.05→상한20x
        "max_leverage":   28,       # 이론: floor(1/(0.03+0.005))=28
        "tp_type":        "fixed",
        "tp_mult":        0.12,      # TP 12.0%
        "sl_mult":        0.03,      # SL 3.0%
        "base_mdd":       0.03,
        "max_hold_bars":  24,        # 24봉 (24시간)
    },

    # ETH 1h LONG #3 — Score 22.58 | min_calmar 2.940, SMA+STDDEV+ADX_INV 횡보 탈출
    # 진입: SMA10>SMA20 AND STD↑&Close>SMA(20) | 필터: ADX(14)≤25
    "EL13_eth1h_SMA_STDDEV_ADX_INV": {
        "id":             "EL13_eth1h_SMA_STDDEV_ADX_INV",
        "symbol":         "ETH/USDT",
        "timeframe":      "1h",
        "direction":      "long",
        "entry_fn":       "entry_long_eth1h_sma_stddev_adx_inv",
        "score":          22.58,
        "survived_windows": 6,
        "avg_calmar":     4.8197,
        "min_calmar":     2.9403,
        "leverage":       20,       # 이론: 1/(0.015+0.005)=50x, safe=40x, ×1.05→상한20x
        "max_leverage":   50,       # 이론: floor(1/(0.015+0.005))=50
        "tp_type":        "fixed",
        "tp_mult":        0.10,      # TP 10.0%
        "sl_mult":        0.015,     # SL 1.5%
        "base_mdd":       0.015,
        "max_hold_bars":  48,        # 48봉 (48시간)
    },

    # ETH 1h LONG #4 — Score 22.14 | min_calmar 3.465 LONG 최고 안정, SMA+EMA 이중추세
    # 진입: SMA10>SMA20 AND EMA5>EMA26>EMA50 | 필터: ATR(14)>ATR_SMA
    "EL14_eth1h_SMA_ATR_SIG_EMA_STACK": {
        "id":             "EL14_eth1h_SMA_ATR_SIG_EMA_STACK",
        "symbol":         "ETH/USDT",
        "timeframe":      "1h",
        "direction":      "long",
        "entry_fn":       "entry_long_eth1h_sma_atr_sig_ema_stack",
        "score":          22.14,
        "survived_windows": 5,
        "avg_calmar":     4.7330,
        "min_calmar":     3.4648,
        "leverage":       20,       # 이론: 1/(0.005+0.005)=100x, SL 타이트→상한20x
        "max_leverage":   100,      # 이론: floor(1/(0.005+0.005))=100
        "tp_type":        "fixed",
        "tp_mult":        0.03,      # TP 3.0%
        "sl_mult":        0.005,     # SL 0.5%
        "base_mdd":       0.005,
        "max_hold_bars":  12,        # 12봉 (12시간)
    },

    # ETH 1h LONG #5 — Score 21.73 | OBV+VWAP+ATR_INV 자금흐름 3중 확인
    # 진입: OBV>OBV_SMA(20) AND Close>VWAP(20) | 필터: ATR(14)≤ATR_SMA
    "EL15_eth1h_OBV_VWAP_ATR_INV": {
        "id":             "EL15_eth1h_OBV_VWAP_ATR_INV",
        "symbol":         "ETH/USDT",
        "timeframe":      "1h",
        "direction":      "long",
        "entry_fn":       "entry_long_eth1h_obv_vwap_atr_inv",
        "score":          21.73,
        "survived_windows": 6,
        "avg_calmar":     5.0107,
        "min_calmar":     2.6462,
        "leverage":       19,       # 이론: 1/(0.04+0.005)=22.2x, safe=17.8x, ×1.05→18.7→19x
        "max_leverage":   22,       # 이론: floor(1/(0.04+0.005))=22
        "tp_type":        "fixed",
        "tp_mult":        0.12,      # TP 12.0%
        "sl_mult":        0.04,      # SL 4.0%
        "base_mdd":       0.04,
        "max_hold_bars":  48,        # 48봉 (48시간)
    },

    # ═══════════════════════════════════════════════════════════
    # ETHUSDT 1시간봉 SHORT 전략 — 상위 5개 (ETHUSDT_1h_WFA_Report.docx)
    # ═══════════════════════════════════════════════════════════

    # ETH 1h SHORT #1 — Score 24.90 | 전 시리즈 최고 Score, survived=10 유일
    # 진입: SAR↓(0.02,0.2) AND AroonDn(25)>70 | 필터: ATR(14)>ATR_SMA
    "ES11_eth1h_PSAR_ATR_SIG_AROON": {
        "id":             "ES11_eth1h_PSAR_ATR_SIG_AROON",
        "symbol":         "ETH/USDT",
        "timeframe":      "1h",
        "direction":      "short",
        "entry_fn":       "entry_short_eth1h_psar_atr_sig_aroon",
        "score":          24.90,
        "survived_windows": 10,
        "avg_calmar":     4.2767,
        "min_calmar":     1.0798,
        "leverage":       13,       # 이론: 1/(0.06+0.005)=15.4x, safe=12.3x, ×1.05→12.9→13x
        "max_leverage":   15,       # 이론: floor(1/(0.06+0.005))=15
        "tp_type":        "fixed",
        "tp_mult":        0.10,      # TP 10.0%
        "sl_mult":        0.06,      # SL 6.0%
        "base_mdd":       0.06,
        "max_hold_bars":  24,        # 24봉 (24시간)
    },

    # ETH 1h SHORT #2 — Score 24.58 | min_calmar 4.195 전시리즈 최고 안정
    # 진입: Close>BB_hi(20,2) AND CMF(20)<-0.1 | 필터: Vol>SMA(20)*1.5
    "ES12_eth1h_BB_CMF_VOLUME": {
        "id":             "ES12_eth1h_BB_CMF_VOLUME",
        "symbol":         "ETH/USDT",
        "timeframe":      "1h",
        "direction":      "short",
        "entry_fn":       "entry_short_eth1h_bb_cmf_volume",
        "score":          24.58,
        "survived_windows": 5,
        "avg_calmar":     6.3417,
        "min_calmar":     4.1950,
        "leverage":       20,       # 이론: 1/(0.01+0.005)=66.7x, safe=53.3x, ×1.05→상한20x
        "max_leverage":   66,       # 이론: floor(1/(0.01+0.005))=66
        "tp_type":        "fixed",
        "tp_mult":        0.06,      # TP 6.0%
        "sl_mult":        0.01,      # SL 1.0%
        "base_mdd":       0.01,
        "max_hold_bars":  48,        # 48봉 (48시간)
    },

    # ETH 1h SHORT #3 — Score 24.11 | survived=8, PSAR+STDDEV+ATR_INV 저변동 역발상
    # 진입: SAR↓(0.02,0.2) AND STD↑&Close<SMA(20) | 필터: ATR(14)≤ATR_SMA
    "ES13_eth1h_PSAR_STDDEV_ATR_INV": {
        "id":             "ES13_eth1h_PSAR_STDDEV_ATR_INV",
        "symbol":         "ETH/USDT",
        "timeframe":      "1h",
        "direction":      "short",
        "entry_fn":       "entry_short_eth1h_psar_stddev_atr_inv",
        "score":          24.11,
        "survived_windows": 8,
        "avg_calmar":     4.2453,
        "min_calmar":     2.1512,
        "leverage":       20,       # 이론: 1/(0.01+0.005)=66.7x, safe=53.3x, ×1.05→상한20x
        "max_leverage":   66,       # 이론: floor(1/(0.01+0.005))=66
        "tp_type":        "fixed",
        "tp_mult":        0.08,      # TP 8.0%
        "sl_mult":        0.01,      # SL 1.0%
        "base_mdd":       0.01,
        "max_hold_bars":  48,        # 48봉 (48시간)
    },

    # ETH 1h SHORT #4 — Score 23.95 | survived=9, WR 과매수+횡보+저거래량 이중 역발상
    # 진입: WR(14)>-20 | 필터: ADX(14)≤25 AND Vol≤SMA(20)*1.5
    "ES14_eth1h_WILLR_ADX_INV_VOL_INV": {
        "id":             "ES14_eth1h_WILLR_ADX_INV_VOL_INV",
        "symbol":         "ETH/USDT",
        "timeframe":      "1h",
        "direction":      "short",
        "entry_fn":       "entry_short_eth1h_willr_adx_inv_vol_inv",
        "score":          23.95,
        "survived_windows": 9,
        "avg_calmar":     2.6355,
        "min_calmar":     1.5525,
        "leverage":       19,       # 이론: 1/(0.04+0.005)=22.2x, safe=17.8x, ×1.05→18.7→19x
        "max_leverage":   22,       # 이론: floor(1/(0.04+0.005))=22
        "tp_type":        "fixed",
        "tp_mult":        0.06,      # TP 6.0%
        "sl_mult":        0.04,      # SL 4.0%
        "base_mdd":       0.04,
        "max_hold_bars":  48,        # 48봉 (48시간)
    },

    # ETH 1h SHORT #5 — Score 23.84 | survived=9, PSAR+거래량 폭발+하방 STDDEV
    # 진입: SAR↓(0.02,0.2) AND STD↑&Close<SMA(20) | 필터: Vol>SMA(20)*1.5
    "ES15_eth1h_PSAR_VOLUME_STDDEV": {
        "id":             "ES15_eth1h_PSAR_VOLUME_STDDEV",
        "symbol":         "ETH/USDT",
        "timeframe":      "1h",
        "direction":      "short",
        "entry_fn":       "entry_short_eth1h_psar_volume_stddev",
        "score":          23.84,
        "survived_windows": 9,
        "avg_calmar":     3.7774,
        "min_calmar":     1.4244,
        "leverage":       20,       # 이론: 1/(0.03+0.005)=28.6x, safe=22.9x, ×1.05→상한20x
        "max_leverage":   28,       # 이론: floor(1/(0.03+0.005))=28
        "tp_type":        "fixed",
        "tp_mult":        0.05,      # TP 5.0%
        "sl_mult":        0.03,      # SL 3.0%
        "base_mdd":       0.03,
        "max_hold_bars":  48,        # 48봉 (48시간)
    },

    # ═══════════════════════════════════════════════════════════════
    # ETHUSDT 4시간봉 LONG 전략 (5개) — ETHUSDT_4h_WFA_Report.docx
    # 1,870개 전략 → IQR×3 제거 885개 → Score 상위 5개
    # ═══════════════════════════════════════════════════════════════

    # ETH 4h LONG #1 — Score 29.73 | survived=9, 변동성 확대+고거래량+횡보 제거
    # 진입: STD↑&Close>SMA(20) | 필터: Vol>SMA(20)×1.5 AND ADX(14)≤25
    "EL16_eth4h_VOLUME_STDDEV_ADX_INV": {
        "id":             "EL16_eth4h_VOLUME_STDDEV_ADX_INV",
        "symbol":         "ETH/USDT",
        "timeframe":      "4h",
        "direction":      "long",
        "entry_fn":       "entry_long_eth4h_volume_stddev_adx_inv",
        "score":          29.73,
        "survived_windows": 9,
        "avg_calmar":     7.1764,
        "min_calmar":     1.2820,
        "leverage":       20,       # min((1-0.005)/0.015×0.8, 20)=20x
        "max_leverage":   20,
        "tp_type":        "fixed",
        "tp_mult":        0.12,      # TP 12.0%
        "sl_mult":        0.015,     # SL 1.5%
        "base_mdd":       0.015,
        "max_hold_bars":  48,        # 48봉 (192시간)
    },

    # ETH 4h LONG #2 — Score 29.12 | survived=9, 일목+OBV+VWAP 3중 확인 단기형
    # 진입: Tenkan>Kijun AND OBV>OBV_SMA(20) AND Close>VWAP(20)
    "EL17_eth4h_ICHIMOKU_OBV_VWAP": {
        "id":             "EL17_eth4h_ICHIMOKU_OBV_VWAP",
        "symbol":         "ETH/USDT",
        "timeframe":      "4h",
        "direction":      "long",
        "entry_fn":       "entry_long_eth4h_ichimoku_obv_vwap",
        "score":          29.12,
        "survived_windows": 9,
        "avg_calmar":     7.1764,
        "min_calmar":     1.4965,
        "leverage":       20,       # min((1-0.005)/0.02×0.8, 20)=20x
        "max_leverage":   20,
        "tp_type":        "fixed",
        "tp_mult":        0.10,      # TP 10.0%
        "sl_mult":        0.02,      # SL 2.0%
        "base_mdd":       0.02,
        "max_hold_bars":  4,         # 4봉 (16시간)
    },

    # ETH 4h LONG #3 — Score 29.03 | survived=9, MACD+VWAP+저거래량 조용한 추세
    # 진입: MACD>Sig(12,26,9) AND Close>VWAP(20) | 필터: Vol≤SMA(20)×1.5
    "EL18_eth4h_MACD_VWAP_VOL_INV": {
        "id":             "EL18_eth4h_MACD_VWAP_VOL_INV",
        "symbol":         "ETH/USDT",
        "timeframe":      "4h",
        "direction":      "long",
        "entry_fn":       "entry_long_eth4h_macd_vwap_vol_inv",
        "score":          29.03,
        "survived_windows": 9,
        "avg_calmar":     4.9635,
        "min_calmar":     0.8906,
        "leverage":       20,       # min((1-0.005)/0.01×0.8, 20)=20x (상한)
        "max_leverage":   20,
        "tp_type":        "fixed",
        "tp_mult":        0.10,      # TP 10.0%
        "sl_mult":        0.01,      # SL 1.0%
        "base_mdd":       0.01,
        "max_hold_bars":  24,        # 24봉 (96시간)
    },

    # ETH 4h LONG #4 — Score 28.13 | survived=9, 일목+VWAP 2지표 단순 안정형
    # 진입: Tenkan>Kijun AND Close>VWAP(20)
    "EL19_eth4h_ICHIMOKU_VWAP": {
        "id":             "EL19_eth4h_ICHIMOKU_VWAP",
        "symbol":         "ETH/USDT",
        "timeframe":      "4h",
        "direction":      "long",
        "entry_fn":       "entry_long_eth4h_ichimoku_vwap",
        "score":          28.13,
        "survived_windows": 9,
        "avg_calmar":     2.9437,
        "min_calmar":     1.6028,
        "leverage":       20,       # min((1-0.005)/0.01×0.8, 20)=20x (상한)
        "max_leverage":   20,
        "tp_type":        "fixed",
        "tp_mult":        0.08,      # TP 8.0%
        "sl_mult":        0.01,      # SL 1.0%
        "base_mdd":       0.01,
        "max_hold_bars":  24,        # 24봉 (96시간)
    },

    # ETH 4h LONG #5 — Score 28.13 | survived=9, 일목+VWAP+ATR 저변동성 필터
    # 진입: Tenkan>Kijun AND Close>VWAP(20) | 필터: ATR(14)≤ATR_SMA
    "EL20_eth4h_ICHIMOKU_VWAP_ATR_INV": {
        "id":             "EL20_eth4h_ICHIMOKU_VWAP_ATR_INV",
        "symbol":         "ETH/USDT",
        "timeframe":      "4h",
        "direction":      "long",
        "entry_fn":       "entry_long_eth4h_ichimoku_vwap_atr_inv",
        "score":          28.13,
        "survived_windows": 9,
        "avg_calmar":     2.9437,
        "min_calmar":     1.6028,
        "leverage":       20,       # min((1-0.005)/0.01×0.8, 20)=20x (상한)
        "max_leverage":   20,
        "tp_type":        "fixed",
        "tp_mult":        0.08,      # TP 8.0%
        "sl_mult":        0.01,      # SL 1.0%
        "base_mdd":       0.01,
        "max_hold_bars":  24,        # 24봉 (96시간)
    },

    # ═══════════════════════════════════════════════════════════════
    # ETHUSDT 4시간봉 SHORT 전략 (5개) — ETHUSDT_4h_WFA_Report.docx
    # ═══════════════════════════════════════════════════════════════

    # ETH 4h SHORT #1 — Score 29.09 | survived=11 (전체 데이터셋 최고), 일목+VWAP 앵커
    # 진입: Tenkan<Kijun AND Close<VWAP(20)
    "ES16_eth4h_ICHIMOKU_VWAP": {
        "id":             "ES16_eth4h_ICHIMOKU_VWAP",
        "symbol":         "ETH/USDT",
        "timeframe":      "4h",
        "direction":      "short",
        "entry_fn":       "entry_short_eth4h_ichimoku_vwap",
        "score":          29.09,
        "survived_windows": 11,
        "avg_calmar":     2.2982,
        "min_calmar":     1.1119,
        "leverage":       19,       # min((1-0.005)/0.04×0.8, 20)=19.8→19x
        "max_leverage":   24,
        "tp_type":        "fixed",
        "tp_mult":        0.05,      # TP 5.0%
        "sl_mult":        0.04,      # SL 4.0%
        "base_mdd":       0.04,
        "max_hold_bars":  24,        # 24봉 (96시간)
    },

    # ETH 4h SHORT #2 — Score 29.09 | survived=11 (전체 데이터셋 최고), ATR 저변동 필터
    # 진입: Tenkan<Kijun AND Close<VWAP(20) | 필터: ATR(14)≤ATR_SMA
    "ES17_eth4h_ICHIMOKU_VWAP_ATR_INV": {
        "id":             "ES17_eth4h_ICHIMOKU_VWAP_ATR_INV",
        "symbol":         "ETH/USDT",
        "timeframe":      "4h",
        "direction":      "short",
        "entry_fn":       "entry_short_eth4h_ichimoku_vwap_atr_inv",
        "score":          29.09,
        "survived_windows": 11,
        "avg_calmar":     2.2982,
        "min_calmar":     1.1119,
        "leverage":       19,       # min((1-0.005)/0.04×0.8, 20)=19.8→19x
        "max_leverage":   24,
        "tp_type":        "fixed",
        "tp_mult":        0.05,      # TP 5.0%
        "sl_mult":        0.04,      # SL 4.0%
        "base_mdd":       0.04,
        "max_hold_bars":  24,        # 24봉 (96시간)
    },

    # ETH 4h SHORT #3 — Score 27.14 | survived=9, OBV 매도세 확인 추가
    # 진입: Tenkan<Kijun AND OBV<OBV_SMA(20) AND Close<VWAP(20)
    "ES18_eth4h_ICHIMOKU_OBV_VWAP": {
        "id":             "ES18_eth4h_ICHIMOKU_OBV_VWAP",
        "symbol":         "ETH/USDT",
        "timeframe":      "4h",
        "direction":      "short",
        "entry_fn":       "entry_short_eth4h_ichimoku_obv_vwap",
        "score":          27.14,
        "survived_windows": 9,
        "avg_calmar":     6.7298,
        "min_calmar":     0.6361,
        "leverage":       19,       # min((1-0.005)/0.04×0.8, 20)=19.8→19x
        "max_leverage":   24,
        "tp_type":        "fixed",
        "tp_mult":        0.05,      # TP 5.0%
        "sl_mult":        0.04,      # SL 4.0%
        "base_mdd":       0.04,
        "max_hold_bars":  24,        # 24봉 (96시간)
    },

    # ETH 4h SHORT #4 — Score 26.84 | survived=8, PSAR+ADX 역발상 횡보 수익
    # 진입: SAR↓(0.02,0.2) | 필터: ADX(14)≤25
    "ES19_eth4h_PSAR_ADX_INV": {
        "id":             "ES19_eth4h_PSAR_ADX_INV",
        "symbol":         "ETH/USDT",
        "timeframe":      "4h",
        "direction":      "short",
        "entry_fn":       "entry_short_eth4h_psar_adx_inv",
        "score":          26.84,
        "survived_windows": 8,
        "avg_calmar":     4.4092,
        "min_calmar":     1.8360,
        "leverage":       20,       # min((1-0.005)/0.02×0.8, 20)=20x
        "max_leverage":   20,
        "tp_type":        "fixed",
        "tp_mult":        0.10,      # TP 10.0%
        "sl_mult":        0.02,      # SL 2.0%
        "base_mdd":       0.02,
        "max_hold_bars":  48,        # 48봉 (192시간)
    },

    # ETH 4h SHORT #5 — Score 26.84 | survived=8, PSAR+ADX+ATR 이중 역필터 보수적
    # 진입: SAR↓(0.02,0.2) | 필터: ADX(14)≤25 AND ATR(14)≤ATR_SMA
    "ES20_eth4h_PSAR_ADX_INV_ATR_INV": {
        "id":             "ES20_eth4h_PSAR_ADX_INV_ATR_INV",
        "symbol":         "ETH/USDT",
        "timeframe":      "4h",
        "direction":      "short",
        "entry_fn":       "entry_short_eth4h_psar_adx_inv_atr_inv",
        "score":          26.84,
        "survived_windows": 8,
        "avg_calmar":     4.4092,
        "min_calmar":     1.8360,
        "leverage":       20,       # min((1-0.005)/0.02×0.8, 20)=20x
        "max_leverage":   20,
        "tp_type":        "fixed",
        "tp_mult":        0.10,      # TP 10.0%
        "sl_mult":        0.02,      # SL 2.0%
        "base_mdd":       0.02,
        "max_hold_bars":  48,        # 48봉 (192시간)
    },

    # ═══════════════════════════════════════════════════════════════
    # XRPUSDT 5분봉 LONG 전략 (5개) — XRPUSDT_5m_WFA_Report.docx
    # 1,100개 전략 → IQR×3 제거 206개 → Score 상위 5개
    # surv≥4 완화 적용 (최대 7윈도우)
    # ═══════════════════════════════════════════════════════════════
    # XRPUSDT 5분봉 SHORT 전략 (5개) — XRPUSDT_5m_WFA_Report.docx
    # ═══════════════════════════════════════════════════════════════
    # XRPUSDT 15분봉 LONG 전략 (5개) — XRPUSDT_15m_WFA_Report.docx
    # 3,227개 전략 → 필터 후 460개 → Score 상위 5개
    # surv≥5, avg_calmar≥1.5, min_calmar≥0.4 기준
    # ═══════════════════════════════════════════════════════════════
    # XRPUSDT 15분봉 SHORT 전략 (5개) — XRPUSDT_15m_WFA_Report.docx
    # ═══════════════════════════════════════════════════════════════
    # XRPUSDT 1시간봉 LONG 전략 (5개) — XRPUSDT_1h_WFA_Report.docx
    # 3,234개 전략 → 필터 후 1,139개 → Score 상위 5개
    # surv≥5, avg_calmar≥1.5, min_calmar≥0.4 기준
    # ═══════════════════════════════════════════════════════════════

    # XRP 1h LONG #1 — Score 26.97 | survived=7, PSAR+EMA스택+저거래량
    "XL11_xrp1h_PSAR_EMA_STACK_VOL_INV": {
        "id":             "XL11_xrp1h_PSAR_EMA_STACK_VOL_INV",
        "symbol":         "XRP/USDT",
        "timeframe":      "1h",
        "direction":      "long",
        "entry_fn":       "entry_long_xrp1h_psar_ema_stack_vol_inv",
        "score":          26.97,
        "survived_windows": 7,
        "avg_calmar":     3.9881,
        "min_calmar":     1.9927,
        "leverage":       20,
        "max_leverage":   20,
        "tp_type":        "fixed",
        "tp_mult":        0.05,      # TP 5.0%
        "sl_mult":        0.005,     # SL 0.5%
        "base_mdd":       0.005,
        "max_hold_bars":  12,        # 12봉 (12시간)
    },

    # XRP 1h LONG #2 — Score 26.29 | survived=6, %K+WR이중과매도+ATR확대
    "XL12_xrp1h_STOCH_WILLR_ATR_SIG": {
        "id":             "XL12_xrp1h_STOCH_WILLR_ATR_SIG",
        "symbol":         "XRP/USDT",
        "timeframe":      "1h",
        "direction":      "long",
        "entry_fn":       "entry_long_xrp1h_stoch_willr_atr_sig",
        "score":          26.29,
        "survived_windows": 6,
        "avg_calmar":     4.7808,
        "min_calmar":     1.5612,
        "leverage":       20,
        "max_leverage":   20,
        "tp_type":        "fixed",
        "tp_mult":        0.12,      # TP 12.0%
        "sl_mult":        0.008,     # SL 0.8%
        "base_mdd":       0.008,
        "max_hold_bars":  48,        # 48봉 (48시간)
    },

    # XRP 1h LONG #3 — Score 26.29 | survived=6, %K과매도+ATR확대
    "XL13_xrp1h_STOCH_ATR_SIG": {
        "id":             "XL13_xrp1h_STOCH_ATR_SIG",
        "symbol":         "XRP/USDT",
        "timeframe":      "1h",
        "direction":      "long",
        "entry_fn":       "entry_long_xrp1h_stoch_atr_sig",
        "score":          26.29,
        "survived_windows": 6,
        "avg_calmar":     4.7808,
        "min_calmar":     1.5612,
        "leverage":       20,
        "max_leverage":   20,
        "tp_type":        "fixed",
        "tp_mult":        0.12,      # TP 12.0%
        "sl_mult":        0.008,     # SL 0.8%
        "base_mdd":       0.008,
        "max_hold_bars":  48,        # 48봉 (48시간)
    },

    # XRP 1h LONG #4 — Score 26.26 | survived=7, PSAR+CMF+Aroon 3중
    "XL14_xrp1h_PSAR_CMF_AROON": {
        "id":             "XL14_xrp1h_PSAR_CMF_AROON",
        "symbol":         "XRP/USDT",
        "timeframe":      "1h",
        "direction":      "long",
        "entry_fn":       "entry_long_xrp1h_psar_cmf_aroon",
        "score":          26.26,
        "survived_windows": 7,
        "avg_calmar":     3.7254,
        "min_calmar":     1.5854,
        "leverage":       20,
        "max_leverage":   20,
        "tp_type":        "fixed",
        "tp_mult":        0.08,      # TP 8.0%
        "sl_mult":        0.005,     # SL 0.5%
        "base_mdd":       0.005,
        "max_hold_bars":  24,        # 24봉 (24시간)
    },

    # XRP 1h LONG #5 — Score 26.18 | survived=8, SMA+OBV+ATR확대
    "XL15_xrp1h_SMA_OBV_ATR_SIG": {
        "id":             "XL15_xrp1h_SMA_OBV_ATR_SIG",
        "symbol":         "XRP/USDT",
        "timeframe":      "1h",
        "direction":      "long",
        "entry_fn":       "entry_long_xrp1h_sma_obv_atr_sig",
        "score":          26.18,
        "survived_windows": 8,
        "avg_calmar":     3.7044,
        "min_calmar":     0.5639,
        "leverage":       20,
        "max_leverage":   20,
        "tp_type":        "fixed",
        "tp_mult":        0.10,      # TP 10.0%
        "sl_mult":        0.008,     # SL 0.8%
        "base_mdd":       0.008,
        "max_hold_bars":  24,        # 24봉 (24시간)
    },

    # ═══════════════════════════════════════════════════════════════
    # XRPUSDT 1시간봉 SHORT 전략 (5개) — XRPUSDT_1h_WFA_Report.docx
    # SHORT #1 Score 32.16 전체 최고, SHORT #2 surv=12 XRP 전체 최고
    # ═══════════════════════════════════════════════════════════════

    # XRP 1h SHORT #1 — Score 32.16 | survived=9, MACD+ADX+Aroon 추세확인
    "XS11_xrp1h_MACD_ADX_AROON": {
        "id":             "XS11_xrp1h_MACD_ADX_AROON",
        "symbol":         "XRP/USDT",
        "timeframe":      "1h",
        "direction":      "short",
        "entry_fn":       "entry_short_xrp1h_macd_adx_aroon",
        "score":          32.16,
        "survived_windows": 9,
        "avg_calmar":     5.5064,
        "min_calmar":     1.4486,
        "leverage":       20,
        "max_leverage":   20,
        "tp_type":        "fixed",
        "tp_mult":        0.06,      # TP 6.0%
        "sl_mult":        0.005,     # SL 0.5%
        "base_mdd":       0.005,
        "max_hold_bars":  12,        # 12봉 (12시간)
    },

    # XRP 1h SHORT #2 — Score 30.10 | survived=12 (XRP 전체 최고!)
    "XS12_xrp1h_SMA_VWAP_AD": {
        "id":             "XS12_xrp1h_SMA_VWAP_AD",
        "symbol":         "XRP/USDT",
        "timeframe":      "1h",
        "direction":      "short",
        "entry_fn":       "entry_short_xrp1h_sma_vwap_ad",
        "score":          30.10,
        "survived_windows": 12,
        "avg_calmar":     2.6568,
        "min_calmar":     0.5578,
        "leverage":       20,
        "max_leverage":   20,
        "tp_type":        "fixed",
        "tp_mult":        0.04,      # TP 4.0%
        "sl_mult":        0.025,     # SL 2.5%
        "base_mdd":       0.025,
        "max_hold_bars":  48,        # 48봉 (48시간)
    },

    # XRP 1h SHORT #3 — Score 30.07 | survived=11, SMA+AD+EMA스택
    "XS13_xrp1h_SMA_AD_EMA_STACK": {
        "id":             "XS13_xrp1h_SMA_AD_EMA_STACK",
        "symbol":         "XRP/USDT",
        "timeframe":      "1h",
        "direction":      "short",
        "entry_fn":       "entry_short_xrp1h_sma_ad_ema_stack",
        "score":          30.07,
        "survived_windows": 11,
        "avg_calmar":     2.7315,
        "min_calmar":     0.7370,
        "leverage":       20,
        "max_leverage":   20,
        "tp_type":        "fixed",
        "tp_mult":        0.08,      # TP 8.0%
        "sl_mult":        0.025,     # SL 2.5%
        "base_mdd":       0.025,
        "max_hold_bars":  24,        # 24봉 (24시간)
    },

    # XRP 1h SHORT #4 — Score 29.98 | survived=7, SMA+AD+ATR확대
    "XS14_xrp1h_SMA_ATR_SIG_AD": {
        "id":             "XS14_xrp1h_SMA_ATR_SIG_AD",
        "symbol":         "XRP/USDT",
        "timeframe":      "1h",
        "direction":      "short",
        "entry_fn":       "entry_short_xrp1h_sma_atr_sig_ad",
        "score":          29.98,
        "survived_windows": 7,
        "avg_calmar":     5.6855,
        "min_calmar":     2.2259,
        "leverage":       20,
        "max_leverage":   20,
        "tp_type":        "fixed",
        "tp_mult":        0.10,      # TP 10.0%
        "sl_mult":        0.02,      # SL 2.0%
        "base_mdd":       0.02,
        "max_hold_bars":  12,        # 12봉 (12시간)
    },

    # XRP 1h SHORT #5 — Score 29.76 | survived=10, MACD+STDDEV+ATR저변동
    "XS15_xrp1h_MACD_STDDEV_ATR_INV": {
        "id":             "XS15_xrp1h_MACD_STDDEV_ATR_INV",
        "symbol":         "XRP/USDT",
        "timeframe":      "1h",
        "direction":      "short",
        "entry_fn":       "entry_short_xrp1h_macd_stddev_atr_inv",
        "score":          29.76,
        "survived_windows": 10,
        "avg_calmar":     5.6045,
        "min_calmar":     0.6770,
        "leverage":       19,
        "max_leverage":   19,
        "tp_type":        "fixed",
        "tp_mult":        0.06,      # TP 6.0%
        "sl_mult":        0.05,      # SL 5.0%
        "base_mdd":       0.05,
        "max_hold_bars":  12,        # 12봉 (12시간)
    },

    # ═══════════════════════════════════════════════════════════════
    # XRPUSDT 4시간봉 LONG 전략 (5개) — XRPUSDT_4h_WFA_Report.docx
    # 1,957개 전략 → 필터 후 → Score 상위 5개씩 선별
    # 선별 기준: surv≥5, avg_calmar≥1.5, min_calmar≥0.4
    # ═══════════════════════════════════════════════════════════════

    # XRP 4h LONG #1 — Score 26.23 | survived=6, ATR확대+켈트너하단+거래량폭증
    "XL16_xrp4h_ATR_SIG_KELTNER_VOLUME": {
        "id":             "XL16_xrp4h_ATR_SIG_KELTNER_VOLUME",
        "symbol":         "XRP/USDT",
        "timeframe":      "4h",
        "direction":      "long",
        "entry_fn":       "entry_long_xrp4h_atr_sig_keltner_volume",
        "score":          26.23,
        "survived_windows": 6,
        "avg_calmar":     4.2129,
        "min_calmar":     1.9575,
        "leverage":       20,
        "max_leverage":   20,
        "tp_type":        "fixed",
        "tp_mult":        0.10,      # TP 10.0%
        "sl_mult":        0.005,     # SL 0.5%
        "base_mdd":       0.005,
        "max_hold_bars":  48,        # 48봉 (192시간)
    },

    # XRP 4h LONG #2 — Score 25.71 | survived=7, EMA+OBV+AD 3중
    "XL17_xrp4h_EMA_OBV_AD": {
        "id":             "XL17_xrp4h_EMA_OBV_AD",
        "symbol":         "XRP/USDT",
        "timeframe":      "4h",
        "direction":      "long",
        "entry_fn":       "entry_long_xrp4h_ema_obv_ad",
        "score":          25.71,
        "survived_windows": 7,
        "avg_calmar":     4.5099,
        "min_calmar":     0.4715,
        "leverage":       20,
        "max_leverage":   20,
        "tp_type":        "fixed",
        "tp_mult":        0.12,      # TP 12.0%
        "sl_mult":        0.015,     # SL 1.5%
        "base_mdd":       0.015,
        "max_hold_bars":  48,        # 48봉 (192시간)
    },

    # XRP 4h LONG #3 — Score 23.91 | survived=6, 일목+VWAP+ADX저변동
    "XL18_xrp4h_ICHIMOKU_VWAP_ADX_INV": {
        "id":             "XL18_xrp4h_ICHIMOKU_VWAP_ADX_INV",
        "symbol":         "XRP/USDT",
        "timeframe":      "4h",
        "direction":      "long",
        "entry_fn":       "entry_long_xrp4h_ichimoku_vwap_adx_inv",
        "score":          23.91,
        "survived_windows": 6,
        "avg_calmar":     3.7891,
        "min_calmar":     1.1120,
        "leverage":       20,
        "max_leverage":   20,
        "tp_type":        "fixed",
        "tp_mult":        0.12,      # TP 12.0%
        "sl_mult":        0.015,     # SL 1.5%
        "base_mdd":       0.015,
        "max_hold_bars":  48,        # 48봉 (192시간)
    },

    # XRP 4h LONG #4 — Score 23.73 | survived=6, 일목+VWAP+AD
    "XL19_xrp4h_ICHIMOKU_VWAP_AD": {
        "id":             "XL19_xrp4h_ICHIMOKU_VWAP_AD",
        "symbol":         "XRP/USDT",
        "timeframe":      "4h",
        "direction":      "long",
        "entry_fn":       "entry_long_xrp4h_ichimoku_vwap_ad",
        "score":          23.73,
        "survived_windows": 6,
        "avg_calmar":     3.0822,
        "min_calmar":     1.8055,
        "leverage":       20,
        "max_leverage":   20,
        "tp_type":        "fixed",
        "tp_mult":        0.12,      # TP 12.0%
        "sl_mult":        0.02,      # SL 2.0%
        "base_mdd":       0.02,
        "max_hold_bars":  24,        # 24봉 (96시간)
    },

    # XRP 4h LONG #5 — Score 23.64 | survived=5, EMA+MOM+저거래량
    "XL20_xrp4h_EMA_MOM_VOL_INV": {
        "id":             "XL20_xrp4h_EMA_MOM_VOL_INV",
        "symbol":         "XRP/USDT",
        "timeframe":      "4h",
        "direction":      "long",
        "entry_fn":       "entry_long_xrp4h_ema_mom_vol_inv",
        "score":          23.64,
        "survived_windows": 5,
        "avg_calmar":     4.6431,
        "min_calmar":     1.3364,
        "leverage":       20,
        "max_leverage":   20,
        "tp_type":        "fixed",
        "tp_mult":        0.08,      # TP 8.0%
        "sl_mult":        0.01,      # SL 1.0%
        "base_mdd":       0.01,
        "max_hold_bars":  48,        # 48봉 (192시간)
    },

    # ═══════════════════════════════════════════════════════════════
    # XRPUSDT 4시간봉 SHORT 전략 (5개) — XRPUSDT_4h_WFA_Report.docx
    # SHORT #1 Score 26.85 최고, SHORT #3·#4·#5 동일 성과 (Score 26.24)
    # ═══════════════════════════════════════════════════════════════

    # XRP 4h SHORT #1 — Score 26.85 | survived=6, RSI+ADX저+저거래량
    "XS16_xrp4h_RSI_ADX_INV_VOL_INV": {
        "id":             "XS16_xrp4h_RSI_ADX_INV_VOL_INV",
        "symbol":         "XRP/USDT",
        "timeframe":      "4h",
        "direction":      "short",
        "entry_fn":       "entry_short_xrp4h_rsi_adx_inv_vol_inv",
        "score":          26.85,
        "survived_windows": 6,
        "avg_calmar":     4.3567,
        "min_calmar":     2.1589,
        "leverage":       20,
        "max_leverage":   20,
        "tp_type":        "fixed",
        "tp_mult":        0.12,      # TP 12.0%
        "sl_mult":        0.015,     # SL 1.5%
        "base_mdd":       0.015,
        "max_hold_bars":  48,        # 48봉 (192시간)
    },

    # XRP 4h SHORT #2 — Score 26.35 | survived=5, OBV+Aroon+EMA스택
    "XS17_xrp4h_OBV_AROON_EMA_STACK": {
        "id":             "XS17_xrp4h_OBV_AROON_EMA_STACK",
        "symbol":         "XRP/USDT",
        "timeframe":      "4h",
        "direction":      "short",
        "entry_fn":       "entry_short_xrp4h_obv_aroon_ema_stack",
        "score":          26.35,
        "survived_windows": 5,
        "avg_calmar":     4.8333,
        "min_calmar":     2.5517,
        "leverage":       20,
        "max_leverage":   20,
        "tp_type":        "fixed",
        "tp_mult":        0.08,      # TP 8.0%
        "sl_mult":        0.015,     # SL 1.5%
        "base_mdd":       0.015,
        "max_hold_bars":  48,        # 48봉 (192시간)
    },

    # XRP 4h SHORT #3 — Score 26.24 | survived=5, MOM+EMA스택+ATR저
    "XS18_xrp4h_MOM_EMA_STACK_ATR_INV": {
        "id":             "XS18_xrp4h_MOM_EMA_STACK_ATR_INV",
        "symbol":         "XRP/USDT",
        "timeframe":      "4h",
        "direction":      "short",
        "entry_fn":       "entry_short_xrp4h_mom_ema_stack_atr_inv",
        "score":          26.24,
        "survived_windows": 5,
        "avg_calmar":     4.8390,
        "min_calmar":     2.4893,
        "leverage":       20,
        "max_leverage":   20,
        "tp_type":        "fixed",
        "tp_mult":        0.12,      # TP 12.0%
        "sl_mult":        0.015,     # SL 1.5%
        "base_mdd":       0.015,
        "max_hold_bars":  48,        # 48봉 (192시간)
    },

    # XRP 4h SHORT #4 — Score 26.24 | survived=5, MOM+ROC+EMA스택
    "XS19_xrp4h_MOM_ROC_EMA_STACK": {
        "id":             "XS19_xrp4h_MOM_ROC_EMA_STACK",
        "symbol":         "XRP/USDT",
        "timeframe":      "4h",
        "direction":      "short",
        "entry_fn":       "entry_short_xrp4h_mom_roc_ema_stack",
        "score":          26.24,
        "survived_windows": 5,
        "avg_calmar":     4.8390,
        "min_calmar":     2.4893,
        "leverage":       20,
        "max_leverage":   20,
        "tp_type":        "fixed",
        "tp_mult":        0.12,      # TP 12.0%
        "sl_mult":        0.015,     # SL 1.5%
        "base_mdd":       0.015,
        "max_hold_bars":  48,        # 48봉 (192시간)
    },

    # XRP 4h SHORT #5 — Score 26.24 | survived=5, MOM+EMA스택 (최단순)
    "XS20_xrp4h_MOM_EMA_STACK": {
        "id":             "XS20_xrp4h_MOM_EMA_STACK",
        "symbol":         "XRP/USDT",
        "timeframe":      "4h",
        "direction":      "short",
        "entry_fn":       "entry_short_xrp4h_mom_ema_stack",
        "score":          26.24,
        "survived_windows": 5,
        "avg_calmar":     4.8390,
        "min_calmar":     2.4893,
        "leverage":       20,
        "max_leverage":   20,
        "tp_type":        "fixed",
        "tp_mult":        0.12,      # TP 12.0%
        "sl_mult":        0.015,     # SL 1.5%
        "base_mdd":       0.015,
        "max_hold_bars":  48,        # 48봉 (192시간)
    },
}
