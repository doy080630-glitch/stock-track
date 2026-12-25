#!/usr/bin/env python3
"""Generate static snapshot.json for the web version of 주식 매매 타이밍.
Uses only Python stdlib + live public market endpoints.
"""
import json, math, os, time, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone, timedelta

KST = timezone(timedelta(hours=9))
UA_CHROME = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"

WATCHLIST = [
    # 1) 기존 12종목 (원본 유지)
    {"symbol": "005930.KS", "name": "삼성전자", "market": "KR", "category": "core"},
    {"symbol": "000660.KS", "name": "SK하이닉스", "market": "KR", "category": "core"},
    {"symbol": "229200.KS", "name": "KODEX 코스닥150", "market": "KR", "category": "core"},
    {"symbol": "035420.KS", "name": "NAVER", "market": "KR", "category": "core"},
    {"symbol": "005380.KS", "name": "현대차", "market": "KR", "category": "core"},
    {"symbol": "GOOGL", "name": "알파벳 A", "market": "US", "category": "core"},
    {"symbol": "NVDA", "name": "엔비디아", "market": "US", "category": "core"},
    {"symbol": "AAPL", "name": "애플", "market": "US", "category": "core"},
    {"symbol": "MSFT", "name": "마이크로소프트", "market": "US", "category": "core"},
    {"symbol": "TSLA", "name": "테슬라", "market": "US", "category": "core"},
    {"symbol": "AMZN", "name": "아마존", "market": "US", "category": "core"},
    {"symbol": "QQQ", "name": "나스닥100 QQQ", "market": "US", "category": "etf"},
    # 2) 토스증권 관심종목 기본 목록 (캡처 IMG_8584~8586, 중복·기존 제외)
    {"symbol": "IREN", "name": "아이렌", "market": "US", "category": "crypto"},
    {"symbol": "PURR", "name": "하이퍼리퀴드 스트래티지스", "market": "US", "category": "crypto"},
    {"symbol": "CRCL", "name": "써클 인터넷 그룹", "market": "US", "category": "crypto"},
    {"symbol": "BTCS", "name": "BTCS", "market": "US", "category": "crypto"},
    {"symbol": "SBET", "name": "샤프링크 게이밍", "market": "US", "category": "crypto"},
    {"symbol": "BMNR", "name": "비트마인 이머션 테크놀로지스", "market": "US", "category": "crypto"},
    {"symbol": "ORN", "name": "오라이온 그룹 홀딩스", "market": "US", "category": "core"},
    {"symbol": "CDNL", "name": "카디널 인프라스트럭처 그룹", "market": "US", "category": "core"},
    {"symbol": "MSTR", "name": "스트래티지", "market": "US", "category": "crypto"},
    {"symbol": "COIN", "name": "코인베이스", "market": "US", "category": "crypto"},
    {"symbol": "SECZ", "name": "시큐리타이즈", "market": "US", "category": "crypto"},
    {"symbol": "INTU", "name": "인튜이트", "market": "US", "category": "core"},
    {"symbol": "AVGO", "name": "브로드컴", "market": "US", "category": "core"},
    {"symbol": "CRWD", "name": "크라우드스트라이크 홀딩스", "market": "US", "category": "core"},
    {"symbol": "MRVL", "name": "마벨 테크놀로지", "market": "US", "category": "core"},
    {"symbol": "SPCX", "name": "스페이스X", "market": "US", "category": "core"},
    {"symbol": "GOOG", "name": "알파벳 C", "market": "US", "category": "core"},
    {"symbol": "MCD", "name": "맥도날드", "market": "US", "category": "core"},
    {"symbol": "KO", "name": "코카콜라", "market": "US", "category": "core"},
    {"symbol": "XOM", "name": "엑슨 모빌", "market": "US", "category": "core"},
    {"symbol": "KMI", "name": "킨더 모건", "market": "US", "category": "core"},
    {"symbol": "LNG", "name": "셰니어 에너지", "market": "US", "category": "core"},
    {"symbol": "WMB", "name": "윌리엄스 컴퍼니스", "market": "US", "category": "core"},
    {"symbol": "STRF", "name": "스트래티지 스트라이프 우선주(10.00%)", "market": "US", "category": "crypto"},
    {"symbol": "STRK", "name": "스트래티지 스트라이크 우선주(8.00%)", "market": "US", "category": "crypto"},
    {"symbol": "STRD", "name": "스트래티지 스트라이드 우선주(10.000%)", "market": "US", "category": "crypto"},
    {"symbol": "STRC", "name": "스트래티지 스트레치 우선주(9.00%)", "market": "US", "category": "crypto"},
    # 3) 토스증권 관심종목 ETF (캡처 IMG_8587~8589, QQQ는 기존)
    {"symbol": "RSSX", "name": "RSSX (미국주식+금·비트코인)", "market": "US", "category": "etf"},
    {"symbol": "SPBC", "name": "SPBC (미국주식+비트코인)", "market": "US", "category": "etf"},
    {"symbol": "MSTY", "name": "MSTY (MSTR 옵션인컴)", "market": "US", "category": "crypto"},
    {"symbol": "VOO", "name": "VOO (S&P 500)", "market": "US", "category": "etf"},
    {"symbol": "DIVO", "name": "DIVO (배당 인컴)", "market": "US", "category": "etf"},
    {"symbol": "JEPI", "name": "JEPI (S&P500 커버드콜)", "market": "US", "category": "etf"},
    {"symbol": "JEPQ", "name": "JEPQ (나스닥100 커버드콜)", "market": "US", "category": "etf"},
    {"symbol": "SCHD", "name": "SCHD (미국 배당)", "market": "US", "category": "etf"},
    {"symbol": "XLV", "name": "XLV (헬스케어)", "market": "US", "category": "etf"},
    {"symbol": "SOXX", "name": "SOXX (반도체)", "market": "US", "category": "etf"},
    {"symbol": "LVHI", "name": "LVHI (해외 저변동 배당)", "market": "US", "category": "etf"},
    {"symbol": "SPYD", "name": "SPYD (S&P500 고배당)", "market": "US", "category": "etf"},
    {"symbol": "ARKK", "name": "ARKK (혁신 기술)", "market": "US", "category": "etf"},
    {"symbol": "XEMD", "name": "XEMD (신흥국 단기채)", "market": "US", "category": "etf"},
    {"symbol": "MLPX", "name": "MLPX (에너지 인프라)", "market": "US", "category": "etf"},
    {"symbol": "HDEF", "name": "HDEF (선진국 배당)", "market": "US", "category": "etf"},
    {"symbol": "IPAC", "name": "IPAC (아시아·태평양)", "market": "US", "category": "etf"},
    {"symbol": "FNDC", "name": "FNDC (해외 소형주)", "market": "US", "category": "etf"},
    {"symbol": "RDIV", "name": "RDIV (S&P 고배당)", "market": "US", "category": "etf"},
    {"symbol": "AVDV", "name": "AVDV (해외 소형 가치)", "market": "US", "category": "etf"},
    {"symbol": "DVY", "name": "DVY (미국 고배당)", "market": "US", "category": "etf"},
    {"symbol": "GPIQ", "name": "GPIQ (나스닥100 커버드콜)", "market": "US", "category": "etf"},
    {"symbol": "GPTY", "name": "GPTY (AI·테크 옵션인컴)", "market": "US", "category": "etf"},
    {"symbol": "292560.KS", "name": "TIGER 일본엔선물", "market": "KR", "category": "core"},
    {"symbol": "TQQQ", "name": "TQQQ (나스닥100 3X)", "market": "US", "category": "etf"},
    {"symbol": "SPXL", "name": "SPXL (S&P500 3X)", "market": "US", "category": "etf"},
    # 4) 사용자 텍스트 지정 ETF 6개
    {"symbol": "BITO", "name": "BITO (비트코인)", "market": "US", "category": "crypto"},
    {"symbol": "QLD", "name": "QLD (나스닥100 2X)", "market": "US", "category": "etf"},
    {"symbol": "HCMT", "name": "HCMT (미국주식 전술)", "market": "US", "category": "etf"},
    {"symbol": "OILK", "name": "OILK (원유)", "market": "US", "category": "etf"},
    {"symbol": "EGGS", "name": "EGGS (토탈리턴 가드)", "market": "US", "category": "etf"},
    {"symbol": "IGLD", "name": "IGLD (금 타깃 인컴)", "market": "US", "category": "etf"},
]

KR_NAMES = {x["symbol"]: x["name"] for x in WATCHLIST}

def http_json(url, headers=None, timeout=8, retries=3):
    last = None
    for attempt in range(retries + 1):
        try:
            req = urllib.request.Request(url, headers=headers or {"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return json.loads(r.read().decode("utf-8", errors="ignore"))
        except Exception as e:
            last = e
            if attempt < retries:
                time.sleep(1.5 * (attempt + 1))
    raise last

def yahoo_chart(symbol, range_="5y", interval="1d"):
    enc = urllib.parse.quote(symbol, safe="")
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{enc}?range={range_}&interval={interval}"
    raw = http_json(url)
    res = raw.get("chart", {}).get("result")
    return res[0] if res else None

def parse_bars(cd):
    if not cd: return [], {}
    meta = cd.get("meta") or {}
    ts_list = cd.get("timestamp") or []
    q = ((cd.get("indicators") or {}).get("quote") or [{}])[0]
    os_, hs, ls, cs, vs = q.get("open") or [], q.get("high") or [], q.get("low") or [], q.get("close") or [], q.get("volume") or []
    bars = []
    for i, ts in enumerate(ts_list):
        if i >= len(cs) or cs[i] is None or os_[i] is None or hs[i] is None or ls[i] is None:
            continue
        dt = datetime.fromtimestamp(ts, tz=KST)
        bars.append({"t": dt.strftime("%Y-%m-%d"), "o": float(os_[i]), "h": float(hs[i]), "l": float(ls[i]), "c": float(cs[i]), "v": float(vs[i] or 0) if i < len(vs) else 0})
    return bars, meta

def sma(vals, n):
    out = [None] * len(vals)
    if len(vals) < n: return out
    s = sum(vals[:n]); out[n-1] = s / n
    for i in range(n, len(vals)):
        s += vals[i] - vals[i-n]; out[i] = s / n
    return out

def bb(vals, n=20, k=2.0):
    mid = sma(vals, n)
    up, lo, pb = [None]*len(vals), [None]*len(vals), [None]*len(vals)
    for i in range(n-1, len(vals)):
        m = mid[i]; win = vals[i-n+1:i+1]
        sd = math.sqrt(sum((x-m)**2 for x in win)/n)
        u, l = m + k*sd, m - k*sd
        up[i], lo[i] = u, l
        pb[i] = ((vals[i]-l)/(u-l)*100.0) if (u-l) > 1e-12 else 50.0
    return mid, up, lo, pb

def rsi(vals, n=14):
    out = [None]*len(vals)
    if len(vals) <= n: return out
    g = [max(0.0, vals[i]-vals[i-1]) for i in range(1, n+1)]
    lo = [max(0.0, vals[i-1]-vals[i]) for i in range(1, n+1)]
    ag, al = sum(g)/n, sum(lo)/n
    out[n] = 100.0 if al == 0 else 100.0 - 100.0/(1+ag/al)
    for i in range(n+1, len(vals)):
        d = vals[i]-vals[i-1]
        ag = (ag*(n-1)+max(0.0,d))/n; al = (al*(n-1)+max(0.0,-d))/n
        out[i] = 100.0 if al == 0 else 100.0 - 100.0/(1+ag/al)
    return out

def stoch(bars, n=14, sm=3):
    rk = [None]*len(bars)
    for i in range(n-1, len(bars)):
        w = bars[i-n+1:i+1]; hh, ll = max(b["h"] for b in w), min(b["l"] for b in w)
        rk[i] = ((bars[i]["c"]-ll)/(hh-ll)*100.0) if (hh-ll) > 1e-12 else 50.0
    out = [None]*len(bars)
    for i in range(len(bars)):
        vs = [rk[j] for j in range(max(0,i-sm+1), i+1) if rk[j] is not None]
        if vs: out[i] = sum(vs)/len(vs)
    return out

def cci(bars, n=20):
    tp = [(b["h"]+b["l"]+b["c"])/3.0 for b in bars]
    out = [None]*len(bars)
    for i in range(n-1, len(bars)):
        w = tp[i-n+1:i+1]; m = sum(w)/n; md = sum(abs(x-m) for x in w)/n
        out[i] = (tp[i]-m)/(0.015*md) if md > 1e-12 else 0.0
    return out

def atr(bars, n=14):
    out = [None]*len(bars)
    if len(bars) < n+1: return out
    trs = [bars[0]["h"]-bars[0]["l"]] + [max(bars[i]["h"]-bars[i]["l"], abs(bars[i]["h"]-bars[i-1]["c"]), abs(bars[i]["l"]-bars[i-1]["c"])) for i in range(1, len(bars))]
    a = sum(trs[:n])/n; out[n-1] = a
    for i in range(n, len(trs)):
        a = (a*(n-1)+trs[i])/n; out[i] = a
    return out

def clamp(v, lo=0.0, hi=100.0): return max(lo, min(hi, v))
def fng_lbl(s): return "극단공포" if s<=24 else ("공포" if s<=44 else ("중립" if s<=55 else ("탐욕" if s<=74 else "극단탐욕")))
def fmt_p(v, cur): return f"₩{round(v):,}" if cur=="KRW" else f"${v:,.2f}"

def idx_fng(key, label, bars, vol_bars=None):
    if len(bars) < 60:
        return {"key": key, "label": label, "score": 50, "rating": "중립", "prev": 50, "week": 50, "month": 50, "year": 50, "axes": [], "history": [], "note": ""}
    cl = [b["c"] for b in bars]
    m20, m120, rs = sma(cl, 20), sma(cl, 120), rsi(cl, 14)
    def at(i):
        c = cl[i]
        mr = (c/cl[max(0,i-20)]-1)*100
        hr = [(cl[j]/cl[j-20]-1)*100 for j in range(max(20,i-250), i+1)]
        s_mom = clamp(sum(1 for x in hr if x<=mr)/max(1,len(hr))*100)
        r20 = [(cl[j]/cl[j-1]-1)*100 for j in range(max(1,i-19), i+1)]
        dv = math.sqrt(sum(min(0,x)**2 for x in r20)/max(1,len(r20)))
        s_vol = clamp(100 - dv/2.2*100)
        if vol_bars and len(vol_bars)>20:
            vc = vol_bars[min(len(vol_bars)-1, i)]["c"]
            s_vol = clamp(s_vol*0.5 + clamp(100-(vc-12)/28*100)*0.5)
        s_rsi = clamp(rs[i] if rs[i] is not None else 50)
        w = cl[max(0,i-251):i+1]; hi, lo = max(w), min(w)
        s_52 = clamp((c-lo)/(hi-lo)*100) if (hi-lo)>1e-12 else 50
        s_st = clamp(50 + (c/(m20[i] or c)-1)*100*8)
        s_lt = clamp(50 + (c/(m120[i] or m20[i] or c)-1)*100*4.5)
        return round((s_mom+s_vol+s_rsi+s_52+s_st+s_lt)/6), [
            {"name":"지수 모멘텀","score":round(s_mom)}, {"name":"하락 변동성","score":round(s_vol)},
            {"name":"RSI","score":round(s_rsi)}, {"name":"52주 고점","score":round(s_52)},
            {"name":"단기 추세","score":round(s_st)}, {"name":"장기 추세","score":round(s_lt)},
        ]
    n = len(bars); cs, ax = at(n-1)
    hist = [{"t": bars[k]["t"][5:], "s": at(k)[0]} for k in range(max(20,n-30), n)]
    vs = [h["s"] for h in hist]
    return {"key":key,"label":label,"score":cs,"rating":fng_lbl(cs),"prev":at(n-2)[0],"week":at(max(0,n-6))[0],"month":at(max(0,n-22))[0],"year":at(max(0,n-252))[0],"axes":ax,"history":hist,"min":min(vs),"avg":round(sum(vs)/len(vs),1),"max":max(vs),"as_of":bars[-1]["t"],"note":f"{label} 일봉 6축 산출 · 각 요소 0(공포)~100(탐욕)"}

def build_stock(item, macro, env, esc, rec):
    """한 종목의 지표·판단을 계산한다. 데이터가 부족하거나 조회에 실패하면 (None, 사유)를 돌려준다."""
    sym = item["symbol"]
    try:
            bars, meta = parse_bars(yahoo_chart(sym, "5y", "1d"))
            if len(bars) < 30:
                return None, f"거래일 데이터 부족({len(bars)}일 < 30일)"
            cl = [b["c"] for b in bars]; vs = [b["v"] for b in bars]
            m5, m20, m60, m100 = sma(cl,5), sma(cl,20), sma(cl,60), sma(cl,100)
            _, bbu, bbl, pb = bb(cl,20,2.0); rs = rsi(cl,14); st = stoch(bars,14,3); cc = cci(bars,20); at = atr(bars,14)
            n = len(bars); i = n-1; cur = cl[i]; prev = cl[i-1]; chg = cur-prev; cp = chg/prev*100
            kr = sym.endswith((".KS",".KQ")); cur_m = "KRW" if kr else "USD"
            cm100 = m100[i] or m60[i] or m20[i] or cur; below = cur < cm100
            bt = {"pctb":5 if kr else 2,"stoch":18 if kr else 15,"cci":-120 if kr else -130,"rsi":30 if kr else 28,"label":"패닉 4/4"} if below else {"pctb":15 if kr else 12,"stoch":24 if kr else 22,"cci":-95 if kr else -100,"rsi":38 if kr else 36,"label":"눌림 4/4"}
            st_t = {"pctb":95 if kr else 96,"stoch":85 if kr else 88,"cci":130 if kr else 140,"rsi":72 if kr else 75}
            def ev(k):
                _pb, _st, _cc, _rs = pb[k] or 50, st[k] or 50, cc[k] or 0, rs[k] or 50
                return _pb, _st, _cc, _rs, [_pb<=bt["pctb"],_st<=bt["stoch"],_cc<=bt["cci"],_rs<=bt["rsi"]], [_pb>=st_t["pctb"],_st>=st_t["stoch"],_cc>=st_t["cci"],_rs>=st_t["rsi"]]
            _pb,_st,_cc,_rs,bh,sh = ev(i); bc_,sc_ = sum(bh),sum(sh)
            sigs=[]; lb=ls=-99
            for k in range(max(25,n-200), n):
                _,_,_,_,b_,s_ = ev(k)
                w = bars[k-19:k+1]; lo_,hi_ = min(x["l"] for x in w), max(x["h"] for x in w)
                pos = (bars[k]["c"]-lo_)/(hi_-lo_) if (hi_-lo_)>1e-12 else 0.5
                if sum(b_)==4 and pos<=0.18 and k-lb>=20: lb=k; sigs.append({"idx":k,"t":bars[k]["t"],"type":"BUY","price":round(bars[k]["c"],2),"tag":"매수(패닉)" if bars[k]["c"]<cm100 else "매수(눌림)"})
                elif sum(s_)>=3 and pos>=0.82 and k-ls>=10: ls=k; sigs.append({"idx":k,"t":bars[k]["t"],"type":"SELL","price":round(bars[k]["c"],2),"tag":"매도(과열)"})
            ca = at[i] or cur*0.025; w20h = max(b["h"] for b in bars[-20:]); w20l = min(b["l"] for b in bars[-20:])
            w60 = sum(cl[-60:])/min(60,n)
            buy1 = min(bbl[i] or cur*0.92, cur*0.97); buy2 = min(w20l*0.96, buy1*0.90); stop = buy2 - 0.5*ca
            tp1 = max((bbu[i] or cur*1.08)*0.98, w20h*0.98, cur*1.04); tp2 = max(w20h*1.02, tp1*1.04)
            rr_e = (tp1-buy1)/max(0.01, buy1-stop); rr_n = (tp1-cur)/max(0.01, cur-stop)
            tr = round(clamp(50+(14 if (m20[i] and cur>m20[i]) else -10)+(12 if (m60[i] and cur>m60[i]) else -8)+(14 if not below else -12)))
            rv = round(clamp(50+(50-_rs)*0.9+(50-_pb)*0.35+bc_*6-sc_*7))
            pa = round(clamp(50+(10 if cur>=w60 else -10)))
            ms = round(clamp(env-esc*4+rec*4))
            tot = round(clamp(tr*0.25+rv*0.30+pa*0.20+ms*0.25))
            act = "분할 매수 검토" if bc_==4 else ("분할 매도 경계" if sc_>=3 else ("관망 · 현금 사수" if esc>=2 and below else ("우호 · 눌림 대기" if tot>=65 else "관망 · 타점 대기")))
            tone = "buy" if bc_==4 or tot>=65 else ("sell" if sc_>=3 else "hold")
            ll = lambda x: "매수" if x>=62 else ("회피" if x<=38 else "대기")
            lenses = [{"name":"추세 추종","score":tr,"state":ll(tr)},{"name":"평균 회귀·역발상","score":rv,"state":ll(rv)},{"name":"수급·가격행동","score":pa,"state":ll(pa)},{"name":"매크로·리스크","score":ms,"state":ll(ms)}]
            sts = [x["state"] for x in lenses]; dom = max(("대기","매수","회피"), key=lambda x: sts.count(x))
            ap = round(sts.count(dom)/4*100)
            tail = 180; off = max(0, n-tail)
            cb = [{"t":bars[k]["t"],"o":round(bars[k]["o"],2),"h":round(bars[k]["h"],2),"l":round(bars[k]["l"],2),"c":round(bars[k]["c"],2),"ma5":round(m5[k],2) if m5[k] else None,"ma20":round(m20[k],2) if m20[k] else None,"ma60":round(m60[k],2) if m60[k] else None,"ma100":round(m100[k],2) if m100[k] else None,"bbu":round(bbu[k],2) if bbu[k] else None,"bbl":round(bbl[k],2) if bbl[k] else None,"rsi":round(rs[k],1) if rs[k] else None} for k in range(off,n)]
            csigs = [{"idx":s["idx"]-off,"t":s["t"],"type":s["type"],"price":s["price"],"tag":s["tag"]} for s in sigs if s["idx"]>=off]
            compact = [[bars[k]["t"], round(bars[k]["o"],2), round(bars[k]["h"],2), round(bars[k]["l"],2), round(bars[k]["c"],2), int(round(bars[k]["v"]))] for k in range(n)]
            return {
                "symbol":sym,"name":item["name"],"market":item["market"],"category":item.get("category","core"),"exchange":meta.get("fullExchangeName") or ("KRX" if kr else "US"),"currency":cur_m,"interval":"1d","bars_count":n,
                "quote":{"price":round(cur,2),"prev":round(prev,2),"chg":round(chg,2),"chg_pct":round(cp,2),"open":round(bars[i]["o"],2),"high":round(bars[i]["h"],2),"low":round(bars[i]["l"],2),"volume":round(vs[i]),"as_of":bars[i]["t"]},
                "verdict":{"action":act,"tone":tone,"score":tot,"sub":f"탈출 {esc}단계 · {'물타기 금지' if esc>=2 else '분할 대응'}","score_sub":"매수 우위" if tot>=62 else ("방어 우위" if tot<=38 else "매수·매도 팽팽"),"buy_cnt":bc_,"sell_cnt":sc_,"weight":"≤15%" if esc>=2 else ("≤30%" if below else "≤50%"),"atr_pct":round(ca/cur*100,1),"banner_title":f"탈출 {esc}단계 · 100일선 {'하회' if below else '상회'}","banner_body":f"100일선({fmt_p(cm100,cur_m)}) 대비 {round((cur/cm100-1)*100,1)}% · 현재 매수 조건 {bc_}/4"},
                "levels":{"buy1":round(buy1,2),"buy1_pct":round((buy1/cur-1)*100,1),"buy2":round(buy2,2),"tp1":round(tp1,2),"tp1_pct":round((tp1/buy1-1)*100,1),"tp2":round(tp2,2),"tp2_now_pct":round((tp2/cur-1)*100,1),"stop":round(stop,2),"stop_pct":round((stop/cur-1)*100,1),"rr_entry":round(rr_e,1),"rr_now":round(rr_n,1)},
                "conditions":{"mode":"하락 추세 — 패닉 매수만" if below else "상승 추세 — 눌림 분할","buy":[{"label":f"볼린저 %B ≤ {bt['pctb']}","val":round(_pb,1),"ok":bool(bh[0])},{"label":f"스토캐스틱 ≤ {bt['stoch']}","val":round(_st,1),"ok":bool(bh[1])},{"label":f"CCI ≤ {bt['cci']}","val":round(_cc,1),"ok":bool(bh[2])},{"label":f"RSI ≤ {bt['rsi']}","val":round(_rs,1),"ok":bool(bh[3])}],"sell":[{"label":f"볼린저 %B ≥ {st_t['pctb']}","val":round(_pb,1),"ok":bool(sh[0])},{"label":f"스토캐스틱 ≥ {st_t['stoch']}","val":round(_st,1),"ok":bool(sh[1])},{"label":f"CCI ≥ +{st_t['cci']}","val":round(_cc,1),"ok":bool(sh[2])},{"label":f"RSI ≥ {st_t['rsi']}","val":round(_rs,1),"ok":bool(sh[3])}],"note":f"4개 동시 충족 시 매수 · 매도는 3개 이상 · 100일선 {fmt_p(cm100,cur_m)}"},
                "scorecard":{"dominant":f"{dom} ({'관망' if dom=='대기' else dom})","agree_pct":ap,"summary":f"4개 관점 중 {dom} {sts.count(dom)}개 · {macro['defense']['badge']}","lenses":lenses,"checks":[{"ok":True,"title":"60봉 평균 단가 기준","desc":f"평균 단가 {fmt_p(w60,cur_m)} 대비 {'위' if cur>=w60 else '아래'}"},{"ok":not below,"title":"100일선 추세","desc":f"100일선 {fmt_p(cm100,cur_m)} {'상회' if not below else '하회 — 보수적 접근'}"}],"profiles":{"trend":{"name":"추세추종형","fit":tr,"cond":f"100일선({fmt_p(cm100,cur_m)}) 회복 돌파 시","entry":f"{fmt_p(tp2,cur_m)} 부근 안착 확인","stop":f"{fmt_p(m20[i] or buy1,cur_m)} 이탈","target":"추세 홀딩"},"reverse":{"name":"역발상 분할형","fit":rv,"cond":f"{bt['label']} 4조건 동시 충족","entry":f"1차 {fmt_p(buy1,cur_m)} / 2차 {fmt_p(buy2,cur_m)}","stop":f"{fmt_p(stop,cur_m)} 종가 이탈","target":f"{fmt_p(tp1,cur_m)} 분할 익절"},"defense":{"name":"보수적 방어형","fit":round(clamp(40+esc*18)),"cond":"VIX 22+ · DXY 106+ · 20주선 이탈","entry":f"현금 50%+, {fmt_p(buy1,cur_m)} 이하 소액","stop":f"{fmt_p(stop,cur_m)}","target":f"{fmt_p(tp1,cur_m)} 청산"}}},
                "chart":{"bars":cb,"signals":csigs,"source":"Yahoo Finance 일봉 5년 · GitHub Pages 정적 스냅샷"},
                "recent_signals":list(reversed(csigs[-8:])),
                "_compact":compact,
            }, None
    except Exception as e:
        return None, f"{type(e).__name__}: {e}"

def build():
    # Macro
    syms = {"KS11":"^KS11","KQ11":"^KQ11","IXIC":"^IXIC","GSPC":"^GSPC","DJI":"^DJI","QQQ":"QQQ","VIX":"^VIX","VXN":"^VXN","DXY":"DX-Y.NYB","TNX":"^TNX","BTC":"BTC-USD","FX":"USDKRW=X"}
    data = {}
    with ThreadPoolExecutor(max_workers=6) as ex:
        futs = {ex.submit(yahoo_chart, s, "1y", "1d"): k for k, s in syms.items()}
        for f in as_completed(futs):
            k = futs[f]
            try: data[k], _ = parse_bars(f.result())
            except Exception: data[k] = []

    try:
        raw_cnn = http_json("https://production.dataviz.cnn.io/index/fearandgreed/graphdata", headers={"User-Agent":UA_CHROME,"Accept":"application/json","Referer":"https://edition.cnn.com/markets/fear-and-greed","Origin":"https://edition.cnn.com"})
        fg = raw_cnn.get("fear_and_greed") or {}
        cs = round(float(fg.get("score", 50)))
        cnn = {"score":cs,"rating":fng_lbl(cs),"as_of":str(fg.get("timestamp",""))[:10]}
    except Exception:
        cnn = {"score": None, "rating": "조회 지연", "as_of": ""}

    try:
        rc = http_json("https://api.alternative.me/fng/?limit=30")
        it = rc.get("data") or []
        hist = [{"t": datetime.fromtimestamp(int(x["timestamp"]),tz=KST).strftime("%m-%d"), "s": int(x["value"])} for x in reversed(it)]
        vs = [h["s"] for h in hist]; cur = int(it[0]["value"])
        cfng = {"key":"CRYPTO","label":"암호화폐","score":cur,"rating":fng_lbl(cur),"prev":int(it[1]["value"]),"week":int(it[7]["value"]),"month":int(it[-1]["value"]),"year":int(it[-1]["value"]),"axes":[{"name":"Alternative.me 공포탐욕","score":cur}],"history":hist,"min":min(vs),"avg":round(sum(vs)/len(vs),1),"max":max(vs),"as_of":datetime.fromtimestamp(int(it[0]["timestamp"]),tz=KST).strftime("%Y-%m-%d"),"note":"Alternative.me Crypto Fear & Greed (최근 30일)"}
    except Exception:
        cfng = idx_fng("CRYPTO","암호화폐", data.get("BTC",[]))

    def ix(sym, nm, mkt, b):
        if not b: return {"symbol":sym,"name":nm,"market":mkt,"price":None,"chg":0,"chg_pct":0}
        c, p = b[-1]["c"], b[-2]["c"] if len(b)>=2 else b[-1]["c"]
        return {"symbol":sym,"name":nm,"market":mkt,"price":round(c,2),"chg":round(c-p,2),"chg_pct":round((c/p-1)*100,2)}

    vb, db, tb, bb_, fb, qb = data.get("VIX",[]), data.get("DXY",[]), data.get("TNX",[]), data.get("BTC",[]), data.get("FX",[]), data.get("QQQ",[])
    vv = round(vb[-1]["c"],2) if vb else None; vc = round((vb[-1]["c"]/vb[-2]["c"]-1)*100,2) if len(vb)>=2 else 0
    dv = round(db[-1]["c"],2) if db else None; dc = round((db[-1]["c"]/db[-2]["c"]-1)*100,2) if len(db)>=2 else 0
    tv = round(tb[-1]["c"],3) if tb else None; tc = round((tb[-1]["c"]/tb[-2]["c"]-1)*100,2) if len(tb)>=2 else 0
    bv = round(bb_[-1]["c"],0) if bb_ else None; bc = round((bb_[-1]["c"]/bb_[-2]["c"]-1)*100,2) if len(bb_)>=2 else 0
    fx = round(fb[-1]["c"],1) if fb else 1450.0
    qcl = [b["c"] for b in qb]; qm = sma(qcl, 100) if len(qcl)>=100 else [None]
    qb_low = bool(qcl and qm[-1] and qcl[-1]<qm[-1])
    esc = sum([bool(vv and vv>=22), bool(dv and dv>=106), bool(tv and tv>=4.5), qb_low])
    esc_r = [t for ok,t in [(vv and vv>=22,f"VIX {vv}≥22"),(dv and dv>=106,f"DXY {dv}≥106"),(tv and tv>=4.5,f"미10년물 {tv}%≥4.5%"),(qb_low,"QQQ 100일선 하회")] if ok]
    rec = sum([bool(vv and vv<18), bool(dv and dv<104), bool(qcl and not qb_low)])
    env = round(clamp(65 + (12 if (vv or 99)<16 else (-12 if (vv or 0)>=20 else 4)) + (-12 if (dv or 0)>=105 else 0) + (-10 if (tv or 0)>=4.5 else 0) + (-12 if qb_low else 0)))

    macro = {
        "indices": [ix("^KS11","코스피","KR",data.get("KS11",[])), ix("^KQ11","코스닥","KR",data.get("KQ11",[])), ix("^IXIC","나스닥 종합","US",data.get("IXIC",[])), ix("^GSPC","S&P 500","US",data.get("GSPC",[]))],
        "defense": {
            "badge": "강력 방어 · 현금 확대" if esc>=3 else ("현금 사수 대기 (FOMO 금지)" if esc==2 else ("신중 접근 · 분할 진입" if esc==1 else "우호 환경 · 추세 대응")),
            "env_score": env, "env_label": "우호 · 매수 여건" if env>=60 else ("중립 · 관망" if env>=45 else "현금 방어 · 관망"),
            "escape_stage": esc, "escape_reasons": esc_r,
            "escape_desc": "현금 50% 이상 · 신규 비중 30% 이하" if esc>=2 else "정상 분할 비중 운용",
            "recovery_stage": rec, "recovery_desc": "반등 확인 완료" if rec>=3 else ("부분 회복 중" if rec>=2 else "반등 확인 전까지 대기"),
            "vix": {"val":vv,"chg":vc,"tag":"안정" if (vv or 0)<18 else "경계","desc":"18 미만 — 변동성 낮음" if (vv or 0)<18 else "변동성 확대 구간"},
            "dxy": {"val":dv,"chg":dc,"tag":"106 저항 돌파" if (dv or 0)>=106 else "중립","desc":"106 이상 — 달러 강세 압박" if (dv or 0)>=106 else "달러 압력 제한적"},
            "tnx": {"val":tv,"chg":tc,"tag":"5%대 · 긴축 압박" if (tv or 0)>=5 else ("고금리 경계" if (tv or 0)>=4.5 else "안정권"),"desc":"4.5% 이상 — 성장주 할인율 부담" if (tv or 0)>=4.5 else "금리 부담 완화"},
            "btc": {"val":bv,"chg":bc,"krw":round((bv or 0)*fx),"fx":fx,"tag":"위험선호 양호" if bc>=0 else "위험회피","desc":f"원화 약 ₩{round((bv or 0)*fx):,} · 환율 {fx:,.1f}"},
            "qqq": {"price":round(qcl[-1],2) if qcl else None,"ma100":round(qm[-1],2) if qm[-1] else None,"status":"100일선 하회" if qb_low else "100일선 상회"},
        },
        "fng": {
            "KOSPI": idx_fng("KOSPI","코스피",data.get("KS11",[])),
            "KOSDAQ": idx_fng("KOSDAQ","코스닥",data.get("KQ11",[])),
            "CRYPTO": cfng,
            "NASDAQ": idx_fng("NASDAQ","나스닥",data.get("IXIC",[]),data.get("VXN",[])),
            "DOW": idx_fng("DOW","다우존스",data.get("DJI",[])),
        },
        "cnn_fng": cnn,
        "updated_at": datetime.now(KST).strftime("%Y-%m-%d %H:%M KST"),
    }


    # Stocks (병렬 조회)
    stocks = {}
    compact_by_sym = {}
    failed = []
    with ThreadPoolExecutor(max_workers=6) as ex:
        futs = {ex.submit(build_stock, item, macro, env, esc, rec): item for item in WATCHLIST}
        for f in as_completed(futs):
            item = futs[f]
            try:
                sd, reason = f.result()
            except Exception as e:
                sd, reason = None, f"{type(e).__name__}: {e}"
            if sd is None:
                failed.append((item["symbol"], item["name"], reason))
                print(f"[WARN] {item['symbol']} {item['name']}: {reason}")
            else:
                sd = dict(sd)
                compact_by_sym[item["symbol"]] = sd.pop("_compact", [])
                stocks[item["symbol"]] = sd
    stocks = {it["symbol"]: stocks[it["symbol"]] for it in WATCHLIST if it["symbol"] in stocks}
    if failed:
        print(f"[WARN] 제외 {len(failed)}종목: " + " / ".join(f"{s} {n} — {r}" for s, n, r in failed))

    data_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "stock-data")
    os.makedirs(data_dir, exist_ok=True)
    gen = datetime.now(KST).strftime("%Y-%m-%d %H:%M KST")
    cats = {"core": [], "crypto": [], "etf": []}
    for it in WATCHLIST:
        if it["symbol"] in stocks:
            cats.setdefault(it["category"], []).append(it["symbol"])

    def dump(name, obj):
        path = os.path.join(data_dir, name)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(obj, f, ensure_ascii=False, separators=(",", ":"))
        print(f"Saved {name}: {os.path.getsize(path):,} bytes")
        return path

    payload = {
        "watchlist": WATCHLIST,
        "macro": macro,
        "stocks": stocks,
        "generated_at": gen,
        "categories": {c: len(v) for c, v in cats.items()},
        "bars_range": "5y",
    }
    dump("index.json", payload)
    for c, syms in cats.items():
        dump(f"cat-{c}.json", {
            "category": c,
            "generated_at": gen,
            "count": len(syms),
            "fields": ["t", "o", "h", "l", "c", "v"],
            "stocks": {sym: compact_by_sym[sym] for sym in syms},
        })
    # 기존 호환용: snapshot.json 은 index.json 과 같은 스키마로 유지한다
    dump("snapshot.json", payload)

    ok896 = [s for s in stocks if stocks[s]["bars_count"] >= 896]
    short = [(s, stocks[s]["name"], stocks[s]["bars_count"]) for s in stocks if stocks[s]["bars_count"] < 896]
    print(f"Total {len(stocks)}/{len(WATCHLIST)} stocks · categories " + ", ".join(f"{c}={len(v)}" for c, v in cats.items()))
    print(f"896일선 계산 가능: {len(ok896)}종목 / 데이터 부족: {len(short)}종목 -> " + (" / ".join(f"{s} {n} ({b}일)" for s, n, b in short) or "없음"))

if __name__ == "__main__":
    build()
