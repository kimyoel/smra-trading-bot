"""
core/order_manager.py — ccxt futures 주문 발행 (v3.2 — 잔여 Algo Order 정리 추가)

버그 수정 히스토리:
  v3.2 :
  [FIX9] execute_order() 진입 전 잔여 Algo Order 선제 정리
         - 이전 포지션의 TP/SL이 취소되지 않고 남아있는 경우 대응
         - cancel_all_open_orders(symbol, pos_side=direction) 호출
         - 재진입 후 의도치 않은 부분 청산 방지
  v3.1 :
  [FIX7] cancel_all_open_orders() Hedge Mode 방향별 필터링 구현
         - pos_side 지정 시 해당 positionSide의 주문만 개별 취소
         - 반대 방향 포지션의 TP/SL 보존 (LONG↔SHORT 독립)
         - Algo Order: 개별 조회 후 positionSide 매칭 → algoId 단위 취소
         - 일반 주문: fetch_open_orders 조회 후 positionSide 매칭 취소
  [FIX8] update_atr_tp_sl() 방향별 cancel 호출
         - cancel_all_open_orders(symbol, pos_side=direction) 변경
         - 동일 심볼 반대 방향 TP/SL 삭제 방지
  v3.0 :
  v2.13 : ccxt 4.5.43 + triggerPrice → /fapi/v1/algoOrder 자동 라우팅 (-4120 해결)
  v2.14 :
  [FIX1] cancel_all_open_orders(): 일반 주문 + Algo Order 동시 취소
  [FIX2] close_position_market(): Binance 실시간 포지션 크기 재조회
  [FIX3] SL/강제청산 가격 안전 체크 (_check_sl_above_liquidation)
  v2.15 :
  [FIX4] LONG/SHORT 양방향 지원 구조 추가
         - _place_algo_order(): direction 파라미터 추가
           LONG TP/SL → side="sell" (반대방향 청산)
           SHORT TP/SL → side="buy" (반대방향 청산)
         - _emergency_close(): direction 파라미터 추가
           LONG 긴급청산 → side="sell" / SHORT 긴급청산 → side="buy"
         - execute_order(): strategy의 direction 필드 읽기
           direction="long" (기본값): 기존 매수 진입
           direction="short": 매도 진입, TP/SL side 반전
         - close_position_market(): pos_side 파라미터 추가
  v2.16 :
  [FIX5] 실제 체결가 기반 TP/SL 재계산
         - MARKET 진입 직후 entry_order["average"] 사용
         - average가 None/0이면 fetch_order로 재조회 (최대 3회, 0.5초 간격)
         - 그래도 실패 시 signal entry_price fallback (로그에 경고)
         - 실제 체결가로 tp/sl 재계산 후 algo order 등록
         → 슬리피지로 인한 TP/SL 가격 오차 제거
           position_manager의 side 정보로 올바른 청산 방향 결정
         현재 모든 전략은 direction 미설정 → "long" 기본값 → 기존 동작 유지
         숏 전략 추가 시 registry에 "direction": "short" 추가하면 자동 작동
  v2.17 :
  [FIX6] _check_sl_above_liquidation SHORT 방향 지원 추가
         - LONG: liq ≈ entry × (1 - 1/lev + MMR), SL < liq → 위험
         - SHORT: liq ≈ entry × (1 + 1/lev - MMR), SL > liq → 위험
         - execute_order에서 LONG/SHORT 모두 강제청산 가격 검증
"""

import math
import ccxt
from config import MIN_NOTIONAL
from core.data_manager import exchange, is_hedge_mode
from utils.logger import get_logger

logger = get_logger("order_manager")

# ── 심볼별 수량 precision (바이낸스 선물 기준) ───────────────
AMOUNT_PRECISION = {
    "BTC/USDT":  3,   # 0.001 단위
    "ETH/USDT":  3,   # 0.001 단위
    "XRP/USDT":  0,   # 1 단위 (정수)
}

# ── 심볼별 최소 수량 (바이낸스 선물 기준) ───────────────────
MIN_QTY = {
    "BTC/USDT":  0.001,
    "ETH/USDT":  0.001,
    "XRP/USDT":  1.0,
}

# ── 바이낸스 선물 유지증거금률 (Maintenance Margin Rate) ────
# LONG 포지션 강제청산 가격 ≈ entry × (1 - 1/leverage + MMR)
# SL이 이 가격보다 위에 있어야 강제청산 전에 SL 발동됨
BINANCE_MMR = {
    "BTC/USDT":  0.004,   # 0.4% (소규모 포지션 기준)
    "ETH/USDT":  0.005,   # 0.5%
    "XRP/USDT":  0.005,   # 0.5%
}


# ── 심볼 변환 ────────────────────────────────────────────────
def _to_raw_symbol(symbol: str) -> str:
    """'BTC/USDT' → 'BTCUSDT'"""
    return symbol.split(":")[0].replace("/", "")


def _round_amount(symbol: str, amount: float) -> float:
    """바이낸스 선물 precision에 맞게 수량 내림 처리"""
    precision = AMOUNT_PRECISION.get(symbol, 3)
    factor    = 10 ** precision
    return math.floor(amount * factor) / factor


def _ensure_min_notional(symbol: str, amount: float, entry: float) -> float:
    """
    floor 후 명목가치가 MIN_NOTIONAL 미달이면 한 단계 올림.
    부동소수점 오염 방지: round()로 최종 정리.
    """
    min_not   = MIN_NOTIONAL.get(symbol, 100.0)
    notional  = amount * entry
    precision = AMOUNT_PRECISION.get(symbol, 3)

    if notional < min_not:
        step   = 1 / (10 ** precision)
        bumped = round(amount + step, precision)
        bumped_notional = bumped * entry
        logger.info(
            f"[ORDER] 명목가치 조정: {amount} → {bumped} {symbol.split('/')[0]} "
            f"(${notional:.2f} → ${bumped_notional:.2f}, MIN=${min_not})"
        )
        return bumped

    return amount


def _check_sl_above_liquidation(
    symbol: str,
    entry: float,
    sl: float,
    leverage: int,
    direction: str = "long",
) -> None:
    """
    [v2.14 / v5.1] SL이 강제청산 가격보다 안전한지 검증.

    LONG 강제청산(Liquidation) 근사 가격:
        liq ≈ entry × (1 - 1/leverage + MMR)
        SL < liq 이면 위험 (강제청산 먼저 발동)

    SHORT 강제청산 근사 가격:
        liq ≈ entry × (1 + 1/leverage - MMR)
        SL > liq 이면 위험 (강제청산 먼저 발동)

    레버리지와 TP/SL의 관계 정리:
        - TP/SL 가격은 항상 진입가 기준 '가격 이동 %'로 설정 (레버리지 무관)
        - 레버리지는 손익 배율(자본금 대비 수익률)에만 영향
        - 예: 10x 레버리지 + SL -0.5% → 자본금 -5% 손실 (적절한 리스크)
        - 단, SL이 강제청산 가격보다 유리하지 않으면 SL이 발동 안 됨 → 이 함수로 체크
    """
    mmr = BINANCE_MMR.get(symbol, 0.005)

    if direction == "long":
        liq_est = entry * (1 - 1 / leverage + mmr)
        sl_pct  = (sl - entry) / entry * 100   # 음수
        liq_pct = (liq_est - entry) / entry * 100   # 음수
        is_danger = sl < liq_est
    else:  # short
        liq_est = entry * (1 + 1 / leverage - mmr)
        sl_pct  = (sl - entry) / entry * 100   # 양수
        liq_pct = (liq_est - entry) / entry * 100   # 양수
        is_danger = sl > liq_est

    dir_label = direction.upper()

    if is_danger:
        logger.warning(
            f"[ORDER] ⚠️ SL 강제청산 우선 위험! {symbol} [{dir_label}] | "
            f"SL={sl:.4f} ({sl_pct:.2f}%) vs LiqEst={liq_est:.4f} ({liq_pct:.2f}%) | "
            f"레버리지={leverage}x → SL 발동 전 강제청산될 수 있음"
        )
    else:
        logger.info(
            f"[ORDER] ✅ SL/Liq 안전 확인: {symbol} [{dir_label}] | "
            f"SL={sl:.4f} ({sl_pct:.2f}%) vs LiqEst={liq_est:.4f} ({liq_pct:.2f}%) | "
            f"레버리지={leverage}x"
        )


def set_leverage(symbol: str, leverage: int) -> bool:
    """레버리지 설정"""
    try:
        exchange.set_leverage(leverage, symbol)
        logger.info(f"[ORDER] 레버리지 설정: {symbol} {leverage}x")
        return True
    except Exception as e:
        logger.error(f"[ORDER] 레버리지 설정 실패 {symbol}: {e}")
        return False


def _place_algo_order(
    symbol: str,
    order_type: str,
    stop_price: float,
    amount: float,
    direction: str = "long",   # "long" | "short"
) -> dict:
    """
    TP/SL 주문을 Binance Algo Order API로 전송 (v3.0 Hedge Mode).

    [v3.0] Hedge Mode:
        positionSide="LONG" / "SHORT" 명시 → 해당 포지션에만 TP/SL 적용
        positionSide가 One-way 모드의 reduce-only 역할 대체
    """
    close_side    = "sell" if direction == "long" else "buy"
    position_side = "LONG" if direction == "long" else "SHORT"
    return exchange.create_order(
        symbol=symbol,
        type=order_type,
        side=close_side,
        amount=amount,
        price=None,
        params={
            "positionSide": position_side,
            "triggerPrice":  str(round(stop_price, 2)),
            "workingType":   "MARK_PRICE",
            "timeInForce":   "GTE_GTC",
        },
    )


def _emergency_close(symbol: str, amount: float, direction: str = "long") -> None:
    """
    TP/SL 등록 실패 시 긴급 시장가 청산. (v3.0 Hedge Mode: positionSide 명시)
    무방어 포지션 방지용 안전장치.
    """
    close_side    = "sell" if direction == "long" else "buy"
    position_side = "LONG" if direction == "long" else "SHORT"
    try:
        size = _round_amount(symbol, amount)
        if size <= 0:
            logger.warning(f"[ORDER] ⚠️ 긴급 청산 수량 0 — 스킵 (수동 확인 필요!)")
            return
        exchange.create_order(
            symbol=symbol,
            type="MARKET",
            side=close_side,
            amount=size,
            params={"positionSide": position_side}
        )
        logger.warning(f"[ORDER] ⚠️ 긴급 청산 완료: {symbol} [{position_side}] {size} (TP/SL 등록 실패 대응)")
    except Exception as e:
        logger.error(f"[ORDER] 긴급 청산 실패 {symbol} [{position_side}]: {e} — 수동 확인 필요!")


def execute_order(sig: dict) -> bool:
    """
    진입 주문 + TP + SL 발행. (v3.0: Hedge Mode positionSide 적용)

    [v3.0] Hedge Mode:
        모든 주문에 positionSide="LONG"/"SHORT" 명시
        → 동일 심볼에 LONG + SHORT 독립 포지션 가능
    """
    strategy    = sig["strategy"]
    symbol      = strategy["symbol"]
    strategy_id = strategy["id"]
    leverage    = strategy["leverage"]
    margin      = sig["margin"]
    tp          = sig["tp"]
    sl          = sig["sl"]
    entry       = sig["entry_price"]

    # [v2.16] LONG/SHORT 방향: signal_generator가 설정한 sig["direction"] 우선,
    #          없으면 strategy 필드, 최종 폴백 "long"
    direction  = sig.get("direction") or strategy.get("direction", "long")
    direction  = direction.lower()
    entry_side = "buy"  if direction == "long" else "sell"
    dir_label  = "LONG" if direction == "long" else "SHORT"

    entry_order_id = None
    amount         = 0.0

    try:
        # 0. [v3.2] 진입 전 잔여 Algo Order 정리 (TP/SL 비-OCO 대응)
        # 이전 포지션의 TP/SL이 취소되지 않고 남아있으면
        # 재진입 후 의도치 않은 부분 청산 유발 → 선제적 정리
        try:
            cancel_all_open_orders(symbol, pos_side=direction)
            logger.info(
                f"[ORDER] {strategy_id} 진입 전 잔여 주문 정리 완료 "
                f"({symbol} [{dir_label}])"
            )
        except Exception as _clean_err:
            logger.warning(
                f"[ORDER] {strategy_id} 진입 전 잔여 주문 정리 실패 "
                f"(계속 진행): {_clean_err}"
            )

        # 1. 레버리지 설정
        if not set_leverage(symbol, leverage):
            return False

        # 2. 포지션 수량 계산
        notional = margin * leverage
        amount   = _round_amount(symbol, notional / entry)

        min_qty = MIN_QTY.get(symbol, 0.001)
        if amount < min_qty:
            logger.warning(
                f"[ORDER] {strategy_id} 수량 {amount} < 최소 {min_qty} → 주문 취소\n"
                f"  마진=${margin:.2f}, 레버리지={leverage}x, 명목=${notional:.2f}, 가격={entry}"
            )
            return False

        amount = _ensure_min_notional(symbol, amount, entry)

        # 3. SL / 강제청산 가격 안전 체크 (v5.1: LONG + SHORT 모두 검증)
        _check_sl_above_liquidation(symbol, entry, sl, leverage, direction)

        logger.info(
            f"[ORDER] 진입 시도 | {strategy_id} | {symbol} {dir_label} | "
            f"수량: {amount} | 마진: ${margin:.2f} | {leverage}x | "
            f"TP: {tp:.4f} ({(tp/entry-1)*100:+.2f}%) | "
            f"SL: {sl:.4f} ({(sl/entry-1)*100:+.2f}%) | "
            f"자본기준 TP: {(tp/entry-1)*100*leverage:+.1f}% / SL: {(sl/entry-1)*100*leverage:+.1f}%"
        )

        # 4. MARKET 진입 주문 (v3.0: positionSide 추가)
        position_side = "LONG" if direction == "long" else "SHORT"
        entry_order = exchange.create_order(
            symbol=symbol,
            type="MARKET",
            side=entry_side,   # LONG=buy / SHORT=sell
            amount=amount,
            params={"positionSide": position_side},
        )
        entry_order_id = entry_order.get("id", "N/A")
        logger.info(f"[ORDER] 진입 주문 체결: {entry_order_id} ({dir_label})")

        # [v2.16] 실제 체결가 확인 후 TP/SL 재계산
        # MARKET 주문은 즉시 체결되지만 average 필드가 None일 수 있어 재조회
        import time as _time
        fill_price = entry_order.get("average") or entry_order.get("price")
        if not fill_price or float(fill_price) <= 0:
            for _retry in range(3):
                _time.sleep(0.5)
                try:
                    fetched = exchange.fetch_order(entry_order_id, symbol)
                    fill_price = fetched.get("average") or fetched.get("price")
                    if fill_price and float(fill_price) > 0:
                        logger.info(f"[ORDER] 체결가 재조회 성공 ({_retry+1}회): {fill_price}")
                        break
                except Exception as _fe:
                    logger.warning(f"[ORDER] fetch_order 재시도 {_retry+1}/3 실패: {_fe}")
        if fill_price and float(fill_price) > 0:
            fill_price = float(fill_price)
            # 전략 TP/SL 비율 그대로 실제 체결가에 적용
            strat = sig["strategy"]
            tp_type  = strat.get("tp_type", "fixed")
            tp_mult  = strat.get("tp_mult", 0.01)
            sl_mult  = strat.get("sl_mult", 0.005)
            atr_val  = sig.get("atr", None)
            if tp_type == "atr" and atr_val and float(atr_val) > 0:
                if direction == "long":
                    tp = fill_price + float(atr_val) * tp_mult
                    sl = fill_price - float(atr_val) * sl_mult
                else:
                    tp = fill_price - float(atr_val) * tp_mult
                    sl = fill_price + float(atr_val) * sl_mult
            else:
                if direction == "long":
                    tp = fill_price * (1 + tp_mult)
                    sl = fill_price * (1 - sl_mult)
                else:
                    tp = fill_price * (1 - tp_mult)
                    sl = fill_price * (1 + sl_mult)
            logger.info(
                f"[ORDER] 체결가 기반 TP/SL 재계산 완료 | fill={fill_price:.4f} "
                f"(signal={entry:.4f}, 슬리피지={abs(fill_price-entry)/entry*100:.3f}%) | "
                f"TP={tp:.4f} ({(tp/fill_price-1)*100:+.2f}%) SL={sl:.4f} ({(sl/fill_price-1)*100:+.2f}%)"
            )
        else:
            logger.warning(
                f"[ORDER] 실제 체결가 조회 실패 → signal entry_price({entry:.4f}) fallback 사용"
            )

        # 5. TAKE_PROFIT_MARKET — Algo Order API (v2.13+)
        try:
            tp_resp = _place_algo_order(symbol, "TAKE_PROFIT_MARKET", tp, amount, direction)
            tp_id   = tp_resp.get("id", tp_resp.get("algoId", "N/A"))
            logger.info(f"[ORDER] TP algoOrder 등록: {tp_id} @ {tp:.4f}")
        except Exception as e:
            logger.error(f"[ORDER] TP 등록 실패 → 긴급 청산 실행: {e}")
            _emergency_close(symbol, amount, direction)
            return False

        # 6. STOP_MARKET — Algo Order API (v2.13+)
        try:
            sl_resp = _place_algo_order(symbol, "STOP_MARKET", sl, amount, direction)
            sl_id   = sl_resp.get("id", sl_resp.get("algoId", "N/A"))
            logger.info(f"[ORDER] SL algoOrder 등록: {sl_id} @ {sl:.4f}")
        except Exception as e:
            logger.error(f"[ORDER] SL 등록 실패 → 긴급 청산 실행: {e}")
            _emergency_close(symbol, amount, direction)
            return False

        return True

    except ccxt.InsufficientFunds as e:
        logger.error(f"[ORDER] 잔고 부족 {strategy_id}: {e}")
        if entry_order_id:
            _emergency_close(symbol, amount, direction)
        return False
    except ccxt.InvalidOrder as e:
        logger.error(f"[ORDER] 잘못된 주문 {strategy_id}: {e}")
        if entry_order_id:
            _emergency_close(symbol, amount, direction)
        return False
    except ccxt.ExchangeError as e:
        logger.error(f"[ORDER] 거래소 오류 {strategy_id}: {e}")
        if entry_order_id:
            _emergency_close(symbol, amount, direction)
        return False
    except Exception as e:
        logger.error(f"[ORDER] 알 수 없는 오류 {strategy_id}: {e}")
        if entry_order_id:
            _emergency_close(symbol, amount, direction)
        return False


def cancel_all_open_orders(symbol: str, pos_side: str = "") -> None:
    """
    해당 심볼 미체결 주문 취소 (v3.1: Hedge Mode 방향별 선택적 취소).

    [v3.1] pos_side 지정 시 해당 방향의 주문만 취소.
           pos_side="" (기본): 전체 취소 (하위 호환).
    [v3.2] One-way 모드 호환: is_hedge_mode() False이면 항상 전체 취소.

    Hedge Mode 핵심 변경:
        동일 심볼에 LONG + SHORT 양방향 포지션이 있을 수 있으므로,
        한쪽 방향의 TP/SL만 취소하고 반대편은 보존해야 함.
        → pos_side 지정 시 Algo Order를 개별 조회 후 positionSide 매칭하여 취소.
    """
    raw = _to_raw_symbol(symbol)

    # One-way 모드에서는 positionSide 필터링 불필요 → 항상 전체 취소
    hedge = is_hedge_mode()
    if not hedge:
        pos_side = ""  # One-way에서는 방향 구분 없음

    position_side_filter = ""
    if pos_side:
        position_side_filter = "LONG" if pos_side.lower() == "long" else "SHORT"

    # ① 일반 미체결 주문 취소
    # Binance cancel_all_orders는 positionSide 필터를 지원하지 않으므로
    # pos_side 지정 시 개별 주문 조회 후 매칭 취소
    if not position_side_filter:
        # 방향 미지정 → 전체 취소 (하위 호환)
        try:
            exchange.cancel_all_orders(symbol)
            logger.info(f"[ORDER] {symbol} 일반 미체결 주문 전부 취소")
        except Exception as e:
            logger.error(f"[ORDER] 일반 주문 취소 실패 {symbol}: {e}")
    else:
        # 방향 지정 → 개별 주문 필터링 취소 (반대편 보존)
        try:
            open_orders = exchange.fetch_open_orders(symbol)
            canceled = 0
            for order in open_orders:
                order_ps = (order.get("info", {}).get("positionSide", "") or "").upper()
                if order_ps == position_side_filter:
                    try:
                        exchange.cancel_order(order["id"], symbol)
                        canceled += 1
                    except Exception as ce:
                        logger.warning(f"[ORDER] 개별 주문 취소 실패 {order.get('id')}: {ce}")
            logger.info(
                f"[ORDER] {symbol} [{position_side_filter}] 일반 주문 {canceled}건 취소 "
                f"(전체 {len(open_orders)}건 중)"
            )
        except Exception as e:
            logger.error(f"[ORDER] 일반 주문 조회/취소 실패 {symbol}: {e}")

    # ② Algo Order 취소 (TP/SL은 algoOpenOrders에 있음)
    if not position_side_filter:
        # 방향 미지정 → 전체 Algo Order 취소 (하위 호환)
        try:
            exchange.fapiPrivateDeleteAlgoOpenOrders({"symbol": raw})
            logger.info(f"[ORDER] {symbol} Algo 미체결 주문 전부 취소 (TP/SL)")
        except Exception as e:
            logger.warning(f"[ORDER] Algo 주문 취소 실패 (없을 수도 있음) {symbol}: {e}")
    else:
        # 방향 지정 → Algo Order 개별 조회 후 positionSide 매칭 취소
        try:
            resp = exchange.fapiPrivateGetOpenAlgoOrders({"symbol": raw})
            algo_orders = resp.get("orders", []) if isinstance(resp, dict) else resp
            canceled = 0
            for algo in algo_orders:
                algo_ps = (algo.get("positionSide", "") or "").upper()
                if algo_ps == position_side_filter:
                    algo_id = algo.get("algoId")
                    if algo_id:
                        try:
                            exchange.fapiPrivateDeleteAlgoOrder({"algoId": int(algo_id)})
                            canceled += 1
                        except Exception as ce:
                            logger.warning(f"[ORDER] Algo 개별 취소 실패 algoId={algo_id}: {ce}")
            logger.info(
                f"[ORDER] {symbol} [{position_side_filter}] Algo 주문 {canceled}건 취소 "
                f"(전체 {len(algo_orders)}건 중)"
            )
        except Exception as e:
            logger.warning(f"[ORDER] Algo 주문 조회/취소 실패 {symbol}: {e}")


def close_position_market(symbol: str, size: float = 0.0, pos_side: str = "long") -> bool:
    """
    시장가 강제 청산 (v3.2 Hedge Mode: positionSide 명시).
    [v3.1] One-way 모드 호환: is_hedge_mode() False이면 positionSide 생략.
    [v3.2] 반환 타입 bool — 호출자가 청산 성공 여부를 확인 후 후속 조치 가능.

    [v3.0] 헤지 모드에서는 positionSide="LONG"/"SHORT" 지정 필수.
           동일 심볼에 양 방향 포지션이 있을 수 있으므로 정확한 방향만 청산.

    반환:
        True  = 청산 주문 성공적으로 전송됨
        False = 청산 실패 (수량 0, API 오류 등)
    """
    hedge = is_hedge_mode()
    position_side = "LONG" if pos_side == "long" else "SHORT"

    # Binance 실시간 포지션 크기 재조회 (v3.0: positionSide 매칭)
    try:
        positions = exchange.fetch_positions([symbol])
        for pos in positions:
            contracts = float(pos.get("contracts", 0) or 0)
            if contracts > 0:
                pos_sym = pos["symbol"].split(":")[0]
                binance_pos_side = (pos.get("side", "long") or "long").lower()
                if hedge:
                    # 헤지 모드: 방향 매칭
                    if pos_sym == symbol.split(":")[0] and binance_pos_side == pos_side:
                        size = contracts
                        logger.info(
                            f"[ORDER] 강제청산 실시간 수량 확인: {symbol} [{position_side}] → {size}"
                        )
                        break
                else:
                    # One-way 모드: 방향 무관하게 첫 번째 포지션
                    if pos_sym == symbol.split(":")[0]:
                        size = contracts
                        # One-way에서 side는 포지션 방향 (long=매수포지션 → 매도로 청산)
                        pos_side = binance_pos_side
                        logger.info(
                            f"[ORDER] 강제청산 실시간 수량 확인 (One-way): {symbol} → {size}"
                        )
                        break
    except Exception as e:
        logger.warning(
            f"[ORDER] 강제청산 실시간 조회 실패 — 파라미터 size({size}) 폴백: {e}"
        )

    close_side = "sell" if pos_side == "long" else "buy"
    size = _round_amount(symbol, size)
    if size <= 0:
        logger.warning(f"[ORDER] {symbol} [{position_side}] 강제청산 수량 0 → 스킵")
        return False

    try:
        params = {}
        if hedge:
            params["positionSide"] = position_side
        else:
            params["reduceOnly"] = True

        exchange.create_order(
            symbol=symbol,
            type="MARKET",
            side=close_side,
            amount=size,
            params=params,
        )
        mode_label = "Hedge" if hedge else "One-way"
        logger.info(f"[ORDER] {symbol} [{position_side}] 강제 청산 완료 ({mode_label}, size={size}, side={close_side})")
        return True
    except Exception as e:
        logger.error(f"[ORDER] 강제 청산 실패 {symbol} [{position_side}]: {e}")
        return False


def update_atr_tp_sl(open_positions: dict) -> None:
    """
    [v2.17] ATR 전략 포지션의 TP/SL을 매 봉 갱신.

    호출 시점: main.py 루프에서 포지션 조회 + 강제청산 처리 직후, 신호 생성 전.

    동작:
      1. 보유 포지션 중 tp_type="atr" 전략만 선택
      2. 해당 타임프레임의 최신 ATR 계산
      3. entry price 기반 새 TP/SL 계산
      4. SL Ratchet: SL은 유리한 방향으로만 이동
           LONG  → 새 SL이 기존보다 낮아지면 기존 SL 유지 (손실 범위 확대 금지)
           SHORT → 새 SL이 기존보다 높아지면 기존 SL 유지
      5. 기존 Algo Order 전체 취소 → 새 TP/SL 재등록

    Args:
        open_positions: get_open_positions() 반환값
                        {pos_key: {entry, side, size, strategy_id, symbol, ...}}
                        [v3.0] pos_key = "symbol:LONG" / "symbol:SHORT"
    """
    from strategies.registry import STRATEGY_REGISTRY
    from strategies.indicators import get_atr_value
    from core.data_manager import fetch_ohlcv
    from core.position_manager import get_open_algo_orders, parse_pos_key

    for pos_key, pos_info in open_positions.items():
        symbol, _ = parse_pos_key(pos_key)
        strategy_id = pos_info.get("strategy_id", "")
        if not strategy_id or strategy_id not in STRATEGY_REGISTRY:
            logger.debug(f"[ATR-UPDATE] {symbol} strategy_id 없음 → 스킵")
            continue

        strategy = STRATEGY_REGISTRY[strategy_id]
        if strategy.get("tp_type") != "atr":
            continue  # fixed 전략은 갱신 불필요

        entry     = float(pos_info.get("entry", 0.0))
        direction = pos_info.get("side", "long")
        size      = float(pos_info.get("size", 0.0))
        tf        = strategy["timeframe"]
        tp_mult   = strategy["tp_mult"]
        sl_mult   = strategy["sl_mult"]

        if entry <= 0 or size <= 0:
            logger.warning(f"[ATR-UPDATE] {symbol} entry={entry} or size={size} 이상 → 스킵")
            continue

        # ── 1. 최신 ATR 조회 ─────────────────────────────────
        df = fetch_ohlcv(symbol, tf, limit=50)
        if df is None or len(df) < 14:
            logger.warning(f"[ATR-UPDATE] {symbol} OHLCV 데이터 부족 → 스킵")
            continue

        current_atr = get_atr_value(df)
        if current_atr <= 0:
            logger.warning(f"[ATR-UPDATE] {symbol} ATR={current_atr} 비정상 → 스킵")
            continue

        # ── 2. 새 TP/SL 계산 ─────────────────────────────────
        if direction == "long":
            new_tp = entry + current_atr * tp_mult
            new_sl = entry - current_atr * sl_mult
        else:  # short
            new_tp = entry - current_atr * tp_mult
            new_sl = entry + current_atr * sl_mult

        # ── 3. SL Ratchet — 기존 Algo Order에서 현재 SL 조회 ─
        try:
            existing_orders = get_open_algo_orders(symbol)
            current_sl_price = None
            for o in existing_orders:
                if o.get("orderType") == "STOP_MARKET":
                    current_sl_price = float(
                        o.get("triggerPrice") or o.get("stopPrice") or 0
                    )
                    break

            if current_sl_price and current_sl_price > 0:
                if direction == "long" and new_sl < current_sl_price:
                    logger.info(
                        f"[ATR-UPDATE] {symbol} SL Ratchet 적용 (LONG): "
                        f"새 SL {new_sl:.4f} < 기존 {current_sl_price:.4f} → 기존 유지"
                    )
                    new_sl = current_sl_price
                elif direction == "short" and new_sl > current_sl_price:
                    logger.info(
                        f"[ATR-UPDATE] {symbol} SL Ratchet 적용 (SHORT): "
                        f"새 SL {new_sl:.4f} > 기존 {current_sl_price:.4f} → 기존 유지"
                    )
                    new_sl = current_sl_price
        except Exception as e:
            logger.warning(f"[ATR-UPDATE] {symbol} 기존 SL 조회 실패 → Ratchet 스킵: {e}")

        # ── 4. 기존 Algo Order 취소 (v3.1: 방향별 취소 — 반대편 보존) ──
        try:
            cancel_all_open_orders(symbol, pos_side=direction)
        except Exception as e:
            logger.error(f"[ATR-UPDATE] {symbol} 기존 주문 취소 실패 → 재등록 중단: {e}")
            continue

        # ── 5. 새 TP/SL 재등록 ───────────────────────────────
        size_rounded = _round_amount(symbol, size)
        try:
            tp_resp = _place_algo_order(symbol, "TAKE_PROFIT_MARKET", new_tp, size_rounded, direction)
            tp_id   = tp_resp.get("id", tp_resp.get("algoId", "N/A"))
            logger.info(
                f"[ATR-UPDATE] {symbol} [{direction.upper()}] TP 재등록: "
                f"{new_tp:.4f} (+{(new_tp/entry-1)*100:+.2f}%) | algoId={tp_id} | ATR={current_atr:.2f}"
            )
        except Exception as e:
            logger.error(f"[ATR-UPDATE] {symbol} TP 재등록 실패: {e}")

        try:
            sl_resp = _place_algo_order(symbol, "STOP_MARKET", new_sl, size_rounded, direction)
            sl_id   = sl_resp.get("id", sl_resp.get("algoId", "N/A"))
            logger.info(
                f"[ATR-UPDATE] {symbol} [{direction.upper()}] SL 재등록: "
                f"{new_sl:.4f} ({(new_sl/entry-1)*100:+.2f}%) | algoId={sl_id}"
            )
        except Exception as e:
            logger.error(
                f"[ATR-UPDATE] {symbol} SL 재등록 실패 → 긴급 청산 실행: {e}"
            )
            _emergency_close(symbol, size_rounded, direction)


def fetch_realized_pnl(symbol: str, after_ts: float = 0) -> float:
    """
    [v2.17] 심볼의 실현 PnL 조회 (Binance Income API 사용).

    TP/SL 체결 또는 강제 청산 이후 실제 손익을 가져오기 위해 사용.
    after_ts: 이 Unix 타임스탬프(초) 이후 발생한 PnL만 합산.
    반환: 실현 PnL 합계 (USDT), 조회 실패 시 0.0.
    """
    raw = _to_raw_symbol(symbol)
    try:
        params: dict = {
            "symbol":     raw,
            "incomeType": "REALIZED_PNL",
            "limit":      20,
        }
        if after_ts and after_ts > 0:
            params["startTime"] = int(after_ts * 1000)  # ms 단위

        resp = exchange.fapiPrivateGetIncome(params)
        if not isinstance(resp, list):
            logger.warning(f"[PNL] {symbol} income API 응답 형식 이상: {type(resp)}")
            return 0.0

        total = sum(float(r.get("income", 0)) for r in resp if isinstance(r, dict))
        logger.info(f"[PNL] {symbol} 실현 PnL 조회: {total:+.4f} USDT ({len(resp)}건)")
        return round(total, 4)
    except Exception as e:
        logger.warning(f"[PNL] {symbol} 실현 PnL 조회 실패: {e}")
        return 0.0
