import streamlit as st
import pandas as pd
import numpy as np
import yfinance as yf
import time
from datetime import datetime

st.set_page_config(page_title="Accumulation Screener v7", page_icon="📈", layout="wide", initial_sidebar_state="collapsed")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=DM+Mono:wght@400;500&display=swap');
html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; }
.stApp { background: #0d0f14; }
section[data-testid="stSidebar"] { display: none; }
.block-container { padding: 2rem 2.5rem 4rem; max-width: 1400px; }
.dashboard-header { display:flex; align-items:flex-end; justify-content:space-between; margin-bottom:2rem; padding-bottom:1.5rem; border-bottom:1px solid rgba(255,255,255,0.07); }
.dashboard-title { font-size:28px; font-weight:700; color:#fff; letter-spacing:-0.5px; }
.dashboard-title span { color:#4ade80; }
.dashboard-sub { font-size:13px; color:#555; margin-top:4px; }
.live-badge { display:flex; align-items:center; gap:6px; font-size:11px; color:#4ade80; font-weight:600; }
.live-dot { width:8px; height:8px; border-radius:50%; background:#4ade80; animation:pulse 2s infinite; }
@keyframes pulse { 0%,100%{opacity:1} 50%{opacity:0.4} }
.stat-grid { display:grid; grid-template-columns:repeat(4,1fr); gap:12px; margin-bottom:24px; }
.stat-card { background:#151820; border:1px solid rgba(255,255,255,0.07); border-radius:12px; padding:16px 18px; }
.stat-label { font-size:11px; color:#555; font-weight:500; letter-spacing:0.5px; text-transform:uppercase; margin-bottom:8px; }
.stat-value { font-size:26px; font-weight:700; color:#fff; font-family:'DM Mono',monospace; }
.stat-value.green { color:#4ade80; }
.stat-value.amber { color:#fbbf24; }
.sc { background:#151820; border:1px solid rgba(255,255,255,0.07); border-radius:14px; padding:18px; margin-bottom:4px; }
.sc:hover { border-color:rgba(74,222,128,0.25); }
.sc-rank { font-size:11px; font-family:monospace; margin-bottom:3px; }
.sc-ticker { font-size:26px; font-weight:700; color:#fff; letter-spacing:-0.5px; margin-bottom:1px; }
.sc-company { font-size:12px; color:#666; margin-bottom:2px; }
.sc-stars { font-size:13px; margin-bottom:8px; }
.cap-pill { display:inline-block; font-size:10px; font-weight:600; padding:2px 8px; border-radius:99px; margin-bottom:10px; }
.cap-large { background:rgba(74,222,128,0.12); color:#4ade80; border:1px solid rgba(74,222,128,0.25); }
.cap-mid { background:rgba(251,191,36,0.12); color:#fbbf24; border:1px solid rgba(251,191,36,0.25); }
.cap-small { background:rgba(248,113,113,0.12); color:#f87171; border:1px solid rgba(248,113,113,0.25); }
.buy-pill { font-size:11px; font-weight:700; padding:3px 12px; border-radius:99px; background:rgba(74,222,128,0.15); color:#4ade80; border:1px solid rgba(74,222,128,0.3); }
.nobuy-pill { font-size:11px; font-weight:700; padding:3px 12px; border-radius:99px; background:rgba(248,113,113,0.1); color:#f87171; border:1px solid rgba(248,113,113,0.2); }
.earn-pill { font-size:10px; font-weight:600; padding:2px 10px; border-radius:99px; background:rgba(251,191,36,0.12); color:#fbbf24; border:1px solid rgba(251,191,36,0.25); }
.analysis-section { margin-top:12px; padding-top:12px; border-top:1px solid rgba(255,255,255,0.06); }
.analysis-block { margin-bottom:8px; }
.analysis-header { font-size:10px; font-weight:600; color:#666; text-transform:uppercase; letter-spacing:0.5px; margin-bottom:3px; }
.analysis-text { font-size:12px; line-height:1.6; }
.text-situation { color:#93c5fd; }
.text-opportunity { color:#86efac; }
.text-risk { color:#fca5a5; }
.news-section { margin-top:8px; padding-top:8px; border-top:1px solid rgba(255,255,255,0.06); }
.news-label { font-size:10px; color:#444; text-transform:uppercase; letter-spacing:0.5px; margin-bottom:4px; }
.news-line { font-size:11px; color:#666; margin:3px 0; line-height:1.4; }
.meta-row { font-size:10px; color:#444; font-family:monospace; margin-top:8px; }
.stTextInput input { background:#151820 !important; border:1px solid rgba(255,255,255,0.1) !important; color:#fff !important; border-radius:8px !important; }
.stTabs [data-baseweb="tab-list"] { background:transparent; gap:4px; }
.stTabs [data-baseweb="tab"] { background:#151820 !important; color:#555 !important; border-radius:8px !important; border:1px solid rgba(255,255,255,0.07) !important; font-size:13px !important; padding:6px 18px !important; }
.stTabs [aria-selected="true"] { background:rgba(74,222,128,0.15) !important; color:#4ade80 !important; border-color:rgba(74,222,128,0.3) !important; }
.stButton button { background:linear-gradient(135deg,#4ade80,#22c55e) !important; color:#000 !important; font-weight:700 !important; border:none !important; border-radius:8px !important; padding:10px 28px !important; font-size:14px !important; }
.stProgress > div > div { background:linear-gradient(to right,#4ade80,#22c55e) !important; }
.stDownloadButton button { background:rgba(255,255,255,0.05) !important; color:#666 !important; border:1px solid rgba(255,255,255,0.1) !important; font-size:12px !important; padding:6px 16px !important; }
</style>
""", unsafe_allow_html=True)

TICKERS = [
    "AAPL","MSFT","NVDA","AMZN","META","GOOGL","TSLA","JPM","V","UNH",
    "XOM","LLY","JNJ","MA","AVGO","PG","HD","MRK","CVX","ABBV",
    "BAC","KO","PEP","COST","AMD","ADBE","CRM","TMO","MCD","ABT",
    "CSCO","WMT","ACN","NFLX","INTC","DIS","VZ","PFE","NEE","RTX",
    "HON","QCOM","IBM","GS","MS","ISRG","GILD","NOW","INTU","CAT",
    "DE","BA","GE","LMT","UPS","TXN","AMAT","MU","ORCL","COP",
    "WFC","C","SCHW","ELV","CVS","SHW","APD","MRVL","KLAC","BLK",
    "AXP","AMGN","BMY","MDT","MCK","USB","SLB","OXY","LRCX","HUM"
]

COMPANY_INFO = {
    "AAPL":"Apple · อุปกรณ์อิเล็กทรอนิกส์และซอฟต์แวร์",
    "MSFT":"Microsoft · ซอฟต์แวร์และ Cloud",
    "NVDA":"NVIDIA · ชิป GPU และ AI",
    "AMZN":"Amazon · E-commerce และ Cloud",
    "META":"Meta · โซเชียลมีเดีย",
    "GOOGL":"Alphabet · Search และโฆษณาออนไลน์",
    "TSLA":"Tesla · รถยนต์ไฟฟ้า",
    "JPM":"JPMorgan Chase · ธนาคารและการเงิน",
    "V":"Visa · ระบบชำระเงิน",
    "UNH":"UnitedHealth · ประกันสุขภาพ",
    "XOM":"ExxonMobil · น้ำมันและพลังงาน",
    "LLY":"Eli Lilly · ยาและเภสัชกรรม",
    "JNJ":"Johnson & Johnson · สุขภาพและยา",
    "MA":"Mastercard · ระบบชำระเงิน",
    "AVGO":"Broadcom · เซมิคอนดักเตอร์",
    "PG":"Procter & Gamble · สินค้าอุปโภคบริโภค",
    "HD":"Home Depot · วัสดุก่อสร้างและตกแต่ง",
    "MRK":"Merck · ยาและเภสัชกรรม",
    "CVX":"Chevron · น้ำมันและก๊าซ",
    "ABBV":"AbbVie · ยาชีวภาพ",
    "BAC":"Bank of America · ธนาคาร",
    "KO":"Coca-Cola · เครื่องดื่ม",
    "PEP":"PepsiCo · เครื่องดื่มและอาหาร",
    "COST":"Costco · ค้าปลีกสมาชิก",
    "AMD":"AMD · ชิปประมวลผลและ GPU",
    "ADBE":"Adobe · ซอฟต์แวร์ Creative และ Digital",
    "CRM":"Salesforce · CRM และ Cloud",
    "TMO":"Thermo Fisher · เครื่องมือวิทยาศาสตร์",
    "MCD":"McDonald's · ร้านอาหารฟาสต์ฟู้ด",
    "ABT":"Abbott · อุปกรณ์การแพทย์และยา",
    "CSCO":"Cisco · เครือข่ายและ IT",
    "WMT":"Walmart · ค้าปลีก",
    "ACN":"Accenture · ที่ปรึกษาและ IT",
    "NFLX":"Netflix · Streaming",
    "INTC":"Intel · ชิปประมวลผล",
    "DIS":"Disney · บันเทิงและมีเดีย",
    "VZ":"Verizon · โทรคมนาคม",
    "PFE":"Pfizer · ยาและวัคซีน",
    "NEE":"NextEra Energy · พลังงานหมุนเวียน",
    "RTX":"RTX · อาวุธและการบิน",
    "HON":"Honeywell · อุตสาหกรรมและเทคโนโลยี",
    "QCOM":"Qualcomm · ชิปสมาร์ทโฟน",
    "IBM":"IBM · IT และ Cloud",
    "GS":"Goldman Sachs · วาณิชธนกิจ",
    "MS":"Morgan Stanley · วาณิชธนกิจ",
    "ISRG":"Intuitive Surgical · หุ่นยนต์ผ่าตัด",
    "GILD":"Gilead Sciences · ยาต้านไวรัส",
    "NOW":"ServiceNow · Cloud และ IT Workflow",
    "INTU":"Intuit · ซอฟต์แวร์การเงิน",
    "CAT":"Caterpillar · เครื่องจักรหนัก",
    "DE":"John Deere · เครื่องจักรเกษตร",
    "BA":"Boeing · เครื่องบินและอาวุธ",
    "GE":"GE Aerospace · เครื่องยนต์บิน",
    "LMT":"Lockheed Martin · อาวุธและการบิน",
    "UPS":"UPS · โลจิสติกส์และขนส่ง",
    "TXN":"Texas Instruments · ชิปอิเล็กทรอนิกส์",
    "AMAT":"Applied Materials · เครื่องจักรผลิตชิป",
    "MU":"Micron · หน่วยความจำและแฟลช",
    "ORCL":"Oracle · ฐานข้อมูลและ Cloud",
    "COP":"ConocoPhillips · น้ำมันและก๊าซ",
    "WFC":"Wells Fargo · ธนาคาร",
    "C":"Citigroup · ธนาคารระหว่างประเทศ",
    "SCHW":"Charles Schwab · โบรกเกอร์และการลงทุน",
    "ELV":"Elevance Health · ประกันสุขภาพ",
    "CVS":"CVS Health · ร้านขายยาและสุขภาพ",
    "SHW":"Sherwin-Williams · สีและเคลือบ",
    "APD":"Air Products · ก๊าซอุตสาหกรรม",
    "MRVL":"Marvell Technology · เซมิคอนดักเตอร์",
    "KLAC":"KLA Corporation · เครื่องมือตรวจสอบชิป",
    "BLK":"BlackRock · บริหารสินทรัพย์",
    "AXP":"American Express · บัตรเครดิตและการเงิน",
    "AMGN":"Amgen · ยาชีวภาพ",
    "BMY":"Bristol-Myers Squibb · ยามะเร็งและภูมิคุ้มกัน",
    "MDT":"Medtronic · อุปกรณ์การแพทย์",
    "MCK":"McKesson · จัดจำหน่ายยา",
    "USB":"U.S. Bancorp · ธนาคาร",
    "SLB":"SLB (Schlumberger) · บริการขุดเจาะน้ำมัน",
    "OXY":"Occidental Petroleum · น้ำมันและก๊าซ",
    "LRCX":"Lam Research · เครื่องจักรผลิตชิป",
    "HUM":"Humana · ประกันสุขภาพ",
}

def calc_rsi(prices, period=14):
    delta = prices.diff()
    gain = delta.clip(lower=0).rolling(period).mean()
    loss = (-delta.clip(upper=0)).rolling(period).mean()
    return 100 - (100 / (1 + gain / (loss + 1e-10)))

def calc_obv(close, volume):
    return (np.sign(close.diff().fillna(0)) * volume).cumsum()

def get_market_cap_label(market_cap):
    if market_cap is None:
        return "—", ""
    if market_cap >= 200e9:
        return "Large Cap", "cap-large"
    elif market_cap >= 10e9:
        return "Mid Cap", "cap-mid"
    else:
        return "Small Cap", "cap-small"

def get_news_info(ticker, retries=3, delay=2):
    for attempt in range(retries):
        try:
            t = yf.Ticker(ticker)
            info = t.info
            current = info.get("currentPrice") or info.get("regularMarketPrice")
            target = info.get("targetMeanPrice")
            rec = info.get("recommendationKey", "").replace("_", " ").title()
            upside = round(((target - current) / current) * 100, 1) if target and current and current > 0 else None
            market_cap = info.get("marketCap")
            if not target and attempt < retries - 1:
                time.sleep(delay)
                continue
            earn_date, earn_soon = None, False
            try:
                cal = t.calendar
                if cal is not None and not cal.empty:
                    earn_raw = cal.iloc[0, 0] if hasattr(cal, 'iloc') else None
                    if earn_raw:
                        earn_dt = pd.Timestamp(earn_raw)
                        earn_date = earn_dt.strftime("%d %b %Y")
                        earn_soon = (earn_dt - pd.Timestamp.now()).days <= 14
            except: pass
            headlines = []
            try:
                news = t.news
                if news:
                    for n in news[:2]:
                        title = n.get("title", "")
                        if title and len(title) > 10:
                            headlines.append(title[:85] + ("..." if len(title) > 85 else ""))
            except: pass
            return {"rec": rec if rec else None, "target": round(target, 2) if target else None,
                    "upside": upside, "earn_date": earn_date, "earn_soon": earn_soon,
                    "headlines": headlines, "market_cap": market_cap}
        except Exception:
            if attempt < retries - 1:
                time.sleep(delay)
            continue
    return {"rec": None, "target": None, "upside": None, "earn_date": None,
            "earn_soon": False, "headlines": [], "market_cap": None}

def generate_analysis_b(row):
    vol = row["vol_ratio"]
    rsi = row["rsi"]
    safety = row["safety_score"]
    acc = row["acc_score"]
    obv_up = row.get("obv_rising", False)
    above50 = row.get("above_ma50", False)

    # สถานการณ์
    if vol >= 2.0 and abs(row["change_pct"]) <= 1.5:
        situation = f"Volume เข้ามาสูงถึง {vol:.1f}x ค่าเฉลี่ย แต่ราคายังนิ่ง — สัญญาณ accumulation ชัดเจน"
    elif vol >= 1.3:
        situation = f"Volume เริ่มสูงขึ้น {vol:.1f}x ค่าเฉลี่ย ราคาเปลี่ยนแปลง {row['change_pct']:+.1f}% — อยู่ในช่วงสะสม"
    else:
        situation = f"Volume {vol:.1f}x ค่าเฉลี่ย ยังไม่มีสัญญาณสะสมชัดเจน ราคาเปลี่ยนแปลง {row['change_pct']:+.1f}%"

    # โอกาส
    opps = []
    if obv_up: opps.append("OBV ขึ้นต่อเนื่อง บ่งชี้แรงซื้อสะสม")
    if above50: opps.append("ราคาเหนือ MA50 trend ระยะกลางยังเป็นบวก")
    if 45 <= rsi <= 62: opps.append(f"RSI {rsi:.0f} มีพื้นที่วิ่งต่อได้อีก")
    elif rsi < 45: opps.append(f"RSI {rsi:.0f} ใกล้ oversold โอกาสเด้งกลับ")
    if row.get("upside") and row["upside"] > 5:
        opps.append(f"Analyst ให้ target upside {row['upside']:+.1f}%")
    opportunity = " · ".join(opps) if opps else "ยังไม่มีสัญญาณโอกาสที่ชัดเจน"

    # ความเสี่ยง
    risks = []
    if rsi > 68: risks.append(f"RSI {rsi:.0f} เข้าโซน overbought")
    if not above50: risks.append("ราคาต่ำกว่า MA50 trend ยังไม่ดี")
    if safety < 35: risks.append("ความผันผวนสูง ควรวาง stop loss")
    if row.get("earn_soon"): risks.append(f"Earnings ใกล้มา {row.get('earn_date','')} ความเสี่ยงสูงขึ้น")
    if vol < 1.2: risks.append("Volume ต่ำ สัญญาณยังไม่ยืนยัน")
    risk = " · ".join(risks) if risks else "ความเสี่ยงอยู่ในระดับปกติ"

    return situation, opportunity, risk

def score_stock(ticker, lookback_days=1):
    try:
        hist = yf.Ticker(ticker).history(period="3mo")
        if hist.empty: return None
        hist = hist[hist["Volume"] > 0]
        if len(hist) < 25: return None
        close, volume, high, low = hist["Close"], hist["Volume"], hist["High"], hist["Low"]
        n = len(hist)
        latest_close = close.iloc[-1]
        ref_close = close.iloc[-lookback_days-1] if n > lookback_days+1 else close.iloc[0]
        price_change_pct = ((latest_close - ref_close) / ref_close) * 100
        avg_vol = volume.iloc[-21:-1].mean()
        recent_vol = volume.iloc[-lookback_days:].mean()
        vol_ratio = (recent_vol / avg_vol) if avg_vol > 0 else 1
        vol_score = min(40, max(0, (vol_ratio - 1) * 50))
        obv = calc_obv(close, volume)
        obv_rising = bool(obv.iloc[-1] > obv.rolling(10).mean().iloc[-1])
        obv_score = 20 if obv_rising else 0
        rsi = calc_rsi(close).iloc[-1]
        rsi_score = 20 if 40<=rsi<=60 else 12 if (35<=rsi<40 or 60<rsi<=65) else 5 if (30<=rsi<35 or 65<rsi<=70) else 0
        ma20 = close.rolling(20).mean().iloc[-1]
        ma50 = close.rolling(50).mean().iloc[-1] if n >= 50 else ma20
        above_ma50, above_ma20 = latest_close > ma50, latest_close > ma20
        ma_score = (10 if above_ma50 else 0) + (10 if above_ma20 else 0)
        acc_score = min(100, int(vol_score + obv_score + rsi_score + ma_score))
        atr_pct = ((high-low).rolling(14).mean().iloc[-1] / latest_close) * 100
        dist_ma50 = abs(latest_close - ma50) / ma50 * 100
        vol_std = close.pct_change().dropna().rolling(20).std().iloc[-1] * 100
        safety_score = max(0, min(100, 100 - ((atr_pct*0.4)+(dist_ma50*0.3)+(vol_std*0.3))*8))
        stars = 5 if acc_score>=80 else 4 if acc_score>=65 else 3 if acc_score>=50 else 2 if acc_score>=35 else 1
        ni = get_news_info(ticker)
        high_52w = high.rolling(min(252, n)).max().iloc[-1]
        tech_target = round(high_52w, 2) if high_52w > latest_close * 1.02 else round(latest_close * 1.08, 2)
        tech_upside = round(((tech_target - latest_close) / latest_close) * 100, 1)
        ni["target"] = tech_target
        ni["upside"] = tech_upside
        buy = (acc_score >= 50 and above_ma50 and rsi < 70 and vol_ratio >= 1.2 and safety_score >= 25)
        return {"ticker": ticker, "price": round(latest_close, 2), "change_pct": round(price_change_pct, 2),
                "vol_ratio": round(vol_ratio, 2), "rsi": round(rsi, 1), "acc_score": acc_score,
                "safety_score": round(safety_score, 1), "stars": stars, "obv_rising": obv_rising,
                "above_ma50": above_ma50, "above_ma20": above_ma20, "buy_rec": buy, **ni}
    except: return None

def render_card(row, rank):
    pct = int(row["safety_score"])
    rank_color = "#fbbf24" if rank and rank <= 3 else "#555"
    sign = "+" if row["change_pct"] >= 0 else ""
    chg_color = "#4ade80" if row["change_pct"] >= 0 else "#f87171"
    stars_str = "⭐" * row["stars"] + "☆" * (5 - row["stars"])
    buy_html = '<span class="buy-pill">✅ แนะนำซื้อ</span>' if row["buy_rec"] else '<span class="nobuy-pill">⏳ ยังไม่แนะนำ</span>'
    earn_html = f'&nbsp;<span class="earn-pill">⚠️ Earnings {row["earn_date"]}</span>' if row.get("earn_soon") else ""
    rank_str = f"#{rank:02d}" if rank else "&mdash;"

    company = COMPANY_INFO.get(row["ticker"], row["ticker"])
    cap_label, cap_cls = get_market_cap_label(row.get("market_cap"))
    cap_html = f'<span class="cap-pill {cap_cls}">{cap_label}</span>' if cap_cls else ""

    if row.get("target"):
        u_sign = "+" if (row.get("upside") or 0) > 0 else ""
        u_color = "#4ade80" if (row.get("upside") or 0) > 0 else "#f87171"
        upside_str = f'{u_sign}{row["upside"]}% upside' if row.get("upside") else ""
        target_html = f'<div style="font-size:22px;font-weight:700;color:#60a5fa;font-family:monospace;">${row["target"]}</div><div style="font-size:11px;color:{u_color};">{upside_str}</div>'
    else:
        target_html = '<div style="font-size:13px;color:#444;margin-top:8px;">ไม่มีข้อมูล</div>'

    analyst_html = f'<div style="font-size:10px;color:#444;font-family:monospace;margin-bottom:8px;">analyst: {row["rec"]}</div>' if row.get("rec") else ""

    situation, opportunity, risk = generate_analysis_b(row)

    news_html = ""
    if row.get("headlines"):
        items = "".join([f'<div class="news-line">&middot; {h}</div>' for h in row["headlines"]])
        news_html = f'<div class="news-section"><div class="news-label">ข่าวล่าสุด</div>{items}</div>'

    score_val = row['acc_score']
    rsi_val = row['rsi']
    vol_val = row['vol_ratio']
    safety_val = int(row['safety_score'])

    html = f"""<div class="sc">
<div class="sc-rank" style="color:{rank_color};">{rank_str}</div>
<div class="sc-ticker">{row['ticker']}</div>
<div class="sc-company">{company}</div>
<div style="display:flex;align-items:center;gap:6px;margin-bottom:4px;">{cap_html}</div>
<div class="sc-stars">{stars_str}</div>
<div style="margin-bottom:12px;">{buy_html}{earn_html}</div>
<div style="display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-bottom:10px;">
<div style="background:rgba(255,255,255,0.05);border-radius:8px;padding:10px;text-align:center;">
<div style="font-size:10px;color:#555;text-transform:uppercase;letter-spacing:0.5px;margin-bottom:4px;">ราคาปัจจุบัน</div>
<div style="font-size:22px;font-weight:700;color:#fff;font-family:monospace;">${row['price']}</div>
<div style="font-size:11px;color:{chg_color};font-family:monospace;">{sign}{row['change_pct']}%</div>
</div>
<div style="background:rgba(255,255,255,0.05);border-radius:8px;padding:10px;text-align:center;">
<div style="font-size:10px;color:#555;text-transform:uppercase;letter-spacing:0.5px;margin-bottom:4px;">ราคาเป้าหมาย</div>
{target_html}
</div>
</div>
{analyst_html}
<div style="position:relative;height:6px;background:linear-gradient(to right,#ef4444,#fbbf24,#4ade80);border-radius:99px;margin:0 0 2px;"><div style="position:absolute;top:-5px;left:{pct}%;transform:translateX(-50%);width:16px;height:16px;background:#1a1d26;border:2px solid #fff;border-radius:50%;"></div></div>
<div style="display:flex;justify-content:space-between;font-size:10px;color:#444;margin-bottom:12px;"><span>เสี่ยงสูง</span><span>ปลอดภัย</span></div>
<div class="analysis-section">
<div class="analysis-block"><div class="analysis-header">📊 สถานการณ์</div><div class="analysis-text text-situation">{situation}</div></div>
<div class="analysis-block"><div class="analysis-header">🎯 โอกาส</div><div class="analysis-text text-opportunity">{opportunity}</div></div>
<div class="analysis-block"><div class="analysis-header">⚠️ ความเสี่ยง</div><div class="analysis-text text-risk">{risk}</div></div>
</div>
{news_html}
<div class="meta-row">Score: {score_val} &middot; RSI: {rsi_val} &middot; Vol: {vol_val}x &middot; Safety: {safety_val}</div>
</div>"""
    st.markdown(html, unsafe_allow_html=True)

def run_screener(lookback_days):
    results = []
    prog = st.progress(0)
    status = st.empty()
    for i, t in enumerate(TICKERS):
        status.markdown(f'<div style="font-size:12px;color:#555;">scanning {t}... ({i+1}/{len(TICKERS)})</div>', unsafe_allow_html=True)
        d = score_stock(t, lookback_days=lookback_days)
        if d: results.append(d)
        prog.progress((i+1)/len(TICKERS))
        time.sleep(0.03)
    prog.empty(); status.empty()
    return pd.DataFrame(results)

def sort_df(df, sort_by):
    if sort_by == "Score": return df.sort_values("acc_score", ascending=False)
    elif sort_by == "Upside %": return df.sort_values("upside", ascending=False, na_position="last")
    elif sort_by == "Safety": return df.sort_values("safety_score", ascending=False)
    elif sort_by == "Stars": return df.sort_values("stars", ascending=False)
    return df

# ── Header ──
st.markdown(f"""<div class="dashboard-header">
<div><div class="dashboard-title">Accumulation <span>Screener</span></div>
<div class="dashboard-sub">US Large/Mid Cap &middot; Swing Trade 2-3 สัปดาห์ &middot; Yahoo Finance</div></div>
<div class="live-badge"><div class="live-dot"></div>{datetime.now().strftime("%d %b %Y  %H:%M")}</div>
</div>""", unsafe_allow_html=True)

# ── Search ──
search_input = st.text_input("", placeholder="🔍  ค้นหาหุ้น เช่น TSLA, GOOGL, AMZN  (คั่นด้วย ,)", label_visibility="collapsed")
if search_input.strip():
    tickers_search = [t.strip().upper() for t in search_input.split(",") if t.strip()]
    cols = st.columns(3)
    for i, t in enumerate(tickers_search):
        with st.spinner(f"วิเคราะห์ {t}..."):
            d = score_stock(t, lookback_days=1)
        with cols[i % 3]:
            if d: render_card(d, rank=0)
            else: st.warning(f"ไม่พบข้อมูล {t}")
    st.markdown("---")

# ── Run ──
if st.button("▶  Run Screener"):
    tab1, tab2, tab3 = st.tabs(["  ประจำวัน  ", "  ประจำสัปดาห์  ", "  ประจำเดือน  "])
    for tab, days in zip([tab1, tab2, tab3], [1, 5, 21]):
        with tab:
            df_raw = run_screener(days)
            if df_raw.empty:
                st.warning("ไม่พบข้อมูล"); continue
            buy_count = int(df_raw["buy_rec"].sum())
            top_score = int(df_raw["acc_score"].max())
            safe_count = int((df_raw["safety_score"] >= 60).sum())
            st.markdown(f"""<div class="stat-grid">
<div class="stat-card"><div class="stat-label">หุ้นทั้งหมด</div><div class="stat-value">{len(df_raw)}</div></div>
<div class="stat-card"><div class="stat-label">แนะนำซื้อ</div><div class="stat-value green">{buy_count}</div></div>
<div class="stat-card"><div class="stat-label">Score สูงสุด</div><div class="stat-value amber">{top_score}</div></div>
<div class="stat-card"><div class="stat-label">ความเสี่ยงต่ำ</div><div class="stat-value">{safe_count}</div></div>
</div>""", unsafe_allow_html=True)
            col1, col2 = st.columns([1, 4])
            with col1:
                sort_by = st.selectbox("เรียงโดย", ["Score","Upside %","Safety","Stars"], key=f"sort_{days}")
            with col2:
                csv = df_raw[["ticker","price","change_pct","acc_score","stars","safety_score","rsi","vol_ratio","upside","target","earn_date","buy_rec"]].to_csv(index=False)
                st.markdown('<div style="height:28px;"></div>', unsafe_allow_html=True)
                st.download_button("⬇ Export CSV", data=csv, file_name=f"screener_{datetime.now().strftime('%Y%m%d')}.csv", mime="text/csv", key=f"dl_{days}")
            df_sorted = sort_df(df_raw, sort_by).head(50).reset_index(drop=True)
            rows = df_sorted.to_dict("records")
            for i in range(0, len(rows), 3):
                c1, c2, c3 = st.columns(3)
                for col, idx in zip([c1, c2, c3], [i, i+1, i+2]):
                    if idx < len(rows):
                        with col:
                            render_card(rows[idx], rank=idx+1)
else:
    st.markdown("""<div style="text-align:center;padding:60px 0;">
<div style="font-size:48px;margin-bottom:16px;">📈</div>
<div style="font-size:18px;font-weight:600;color:#fff;margin-bottom:8px;">พร้อมเริ่มค้นหา</div>
<div style="font-size:13px;color:#555;">กด Run Screener เพื่อ scan หุ้น 80 ตัว &middot; ใช้เวลาประมาณ 3-5 นาที</div>
</div>""", unsafe_allow_html=True)
