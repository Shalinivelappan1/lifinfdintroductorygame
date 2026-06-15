import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go

st.set_page_config(page_title="Day 1: Derivatives Intro Game", page_icon="🎲", layout="wide")

st.markdown("""
<style>
.hero{background:linear-gradient(135deg,#0D1B3E 0%,#174EA6 50%,#02B4AC 100%);
padding:24px;border-radius:14px;margin-bottom:16px;color:white;text-align:center;}
.badge-gold{background:#F5A623;color:#0D1B3E;padding:4px 14px;border-radius:20px;
font-weight:bold;font-size:13px;}
</style>
""", unsafe_allow_html=True)

# ── Game setup: 5 rounds, fixed dramatic path ─────────────
def init_game():
    # Fixed, dramatic but simple path (not random) — same story for whole class
    path = [22000, 22330, 21780, 22550, 21500, 22900]  # round 0..5
    return {
        "round": 0,
        "max_rounds": 5,
        "path": path,
        "cash": 100000,           # ₹1L starting cash — small, simple numbers
        "position": None,          # dict or None — only ONE position allowed
        "started": False,
        "over": False,
        "history": [0],
        "name": "Player 1",
    }

if "g1" not in st.session_state:
    st.session_state.g1 = init_game()

g = st.session_state.g1
nifty = g["path"][g["round"]]
prev = g["path"][max(g["round"]-1,0)]

def position_value():
    if not g["position"]:
        return 0
    p = g["position"]
    if p["type"] == "long_future":
        return (nifty - p["entry"]) * 25
    if p["type"] == "short_future":
        return (p["entry"] - nifty) * 25
    if p["type"] == "long_call":
        return max(nifty - p["strike"], 0) * 25 - p["premium"]*25 if g["round"]==g["max_rounds"] else (max(nifty-p["strike"],0) - p["premium"])*25
    if p["type"] == "long_put":
        return (max(p["strike"]-nifty,0) - p["premium"])*25
    return 0

equity = g["cash"] + position_value()

# ── Header ─────────────────────────────────────────────
st.markdown(f"""
<div class="hero">
  <h1>🎲 Welcome to the Markets — Round 1 Game</h1>
  <p style="font-size:15px;">A 10-minute taste of Financial Derivatives</p>
  <span class="badge-gold">Round {g['round']}/{g['max_rounds']} | Nifty: {nifty:,} | Equity: ₹{equity:,.0f}</span>
</div>
""", unsafe_allow_html=True)

col1, col2, col3 = st.columns(3)
col1.metric("Nifty 50 (today)", f"{nifty:,}", f"{nifty-prev:+,}" if g["round"]>0 else None)
col2.metric("Your Cash", f"₹{g['cash']:,.0f}")
col3.metric("Total Equity", f"₹{equity:,.0f}", f"{equity-100000:+,.0f}")

st.sidebar.title("🎮 Controls")
g["name"] = st.sidebar.text_input("Your name", value=g["name"])
if not g["started"]:
    if st.sidebar.button("🚀 Start Game", use_container_width=True):
        g["started"] = True
        st.rerun()
if g["started"] and not g["over"]:
    if st.sidebar.button("⏩ Next Day", use_container_width=True, type="primary"):
        g["round"] = min(g["round"]+1, g["max_rounds"])
        g["history"].append(position_value())
        if g["round"] >= g["max_rounds"]:
            g["over"] = True
        st.rerun()
if st.sidebar.button("🔄 Restart", use_container_width=True):
    for k in list(st.session_state.keys()): del st.session_state[k]
    st.rerun()

# ── Welcome ────────────────────────────────────────────
if not g["started"]:
    st.markdown("""
## The Rules (Keep it Simple!)

You have **₹1,00,000**. The market (Nifty 50) will move over **5 days**.
You can take **ONE position** at the start — then just watch what happens.

### Your 4 Choices

| Choice | What it means | Best if... |
|---|---|---|
| 🟢 **Go LONG (buy futures)** | You profit ₹25 for every point Nifty rises. You LOSE ₹25 for every point it falls. | You think the market goes UP |
| 🔴 **Go SHORT (sell futures)** | You profit ₹25 for every point Nifty falls. You LOSE ₹25 for every point it rises. | You think the market goes DOWN |
| 🎯 **Buy a CALL option** | You profit if Nifty rises a LOT. If it falls, you only lose the small premium you paid. | You think UP, but want safety |
| 🛡️ **Buy a PUT option** | You profit if Nifty falls a LOT. If it rises, you only lose the small premium you paid. | You think DOWN, but want safety |

**No formulas needed today.** Just pick a direction and a tool. We'll unpack WHY it worked (or didn't) at the end.
""")
    st.info("1 lot = 25 units of Nifty. Every ₹1 move in Nifty = ₹25 P&L on futures.")

elif not g["over"]:
    if g["position"] is None:
        st.subheader("🛒 Make Your Bet (one-time choice)")
        col1, col2 = st.columns(2)
        with col1:
            choice = st.radio("What's your view on the market over the next 5 days?", [
                "🟢 LONG Futures — I think Nifty goes UP",
                "🔴 SHORT Futures — I think Nifty goes DOWN",
                "🎯 BUY CALL (strike 22000) — I think UP, but want safety",
                "🛡️ BUY PUT (strike 22000) — I think DOWN, but want safety",
            ])
        with col2:
            st.markdown("**Quick cost check:**")
            st.write("- Futures: no upfront cost shown today (margin ignored for simplicity)")
            st.write("- Call/Put premium: ₹150 per unit = ₹3,750 for 1 lot")

        if st.button("✅ Lock in my position", type="primary"):
            if "LONG Futures" in choice:
                g["position"] = {"type":"long_future","entry":nifty}
            elif "SHORT Futures" in choice:
                g["position"] = {"type":"short_future","entry":nifty}
            elif "CALL" in choice:
                g["position"] = {"type":"long_call","strike":22000,"premium":150}
                g["cash"] -= 150*25
            else:
                g["position"] = {"type":"long_put","strike":22000,"premium":150}
                g["cash"] -= 150*25
            st.rerun()
    else:
        st.subheader(f"📈 Your Position: {g['position']['type'].replace('_',' ').title()}")
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=list(range(g["round"]+1)), y=g["path"][:g["round"]+1],
                                  mode='lines+markers', line=dict(color='#02B4AC', width=3),
                                  marker=dict(size=8)))
        fig.update_layout(title="Nifty 50 So Far", xaxis_title="Day", yaxis_title="Nifty Level", height=320)
        st.plotly_chart(fig, use_container_width=True)

        st.metric("Unrealised P&L", f"₹{position_value():+,.0f}")
        st.caption("Click 'Next Day' in the sidebar to see what happens tomorrow!")

else:
    st.balloons()
    final_pnl = equity - 100000
    st.markdown(f"""
<div style="background:linear-gradient(135deg,#0D1B3E,#02B4AC);padding:24px;border-radius:14px;
text-align:center;color:white;">
<h2>{g['name']}'s Result</h2>
<h1 style="color:#F5A623;">₹{equity:,.0f}</h1>
<p>P&L: {'▲' if final_pnl>=0 else '▼'} ₹{abs(final_pnl):,.0f}</p>
</div>
""", unsafe_allow_html=True)

    fig = go.Figure()
    fig.add_trace(go.Scatter(x=list(range(len(g["path"]))), y=g["path"],
                              mode='lines+markers', line=dict(color='#174EA6', width=3),
                              marker=dict(size=8)))
    fig.update_layout(title="Full 5-Day Nifty Journey", xaxis_title="Day", yaxis_title="Nifty Level", height=320)
    st.plotly_chart(fig, use_container_width=True)

    st.subheader("🎓 So What Just Happened?")
    p = g["position"]
    col1, col2 = st.columns(2)
    with col1:
        if p["type"] == "long_future":
            st.info(f"""
**You went LONG futures at {p['entry']:,}.**
Nifty ended at {g['path'][-1]:,} — a move of {g['path'][-1]-p['entry']:+,} points.
P&L = {g['path'][-1]-p['entry']:+,} × 25 = **₹{(g['path'][-1]-p['entry'])*25:+,.0f}**

Notice: your gain/loss was **exactly proportional** to the move. No limits either way.
""")
        elif p["type"] == "short_future":
            st.info(f"""
**You went SHORT futures at {p['entry']:,}.**
Nifty ended at {g['path'][-1]:,} — a move of {g['path'][-1]-p['entry']:+,} points.
P&L = {p['entry']-g['path'][-1]:+,} × 25 = **₹{(p['entry']-g['path'][-1])*25:+,.0f}**

Notice: you profit when the market FALLS — the mirror image of a long position.
""")
        elif p["type"] == "long_call":
            payoff = max(g['path'][-1]-p['strike'],0)
            st.info(f"""
**You bought a CALL (strike {p['strike']:,}) for ₹{p['premium']}/unit.**
Nifty ended at {g['path'][-1]:,}.
Payoff = max({g['path'][-1]:,} − {p['strike']:,}, 0) = {payoff:,}
Net P&L = ({payoff} − {p['premium']}) × 25 = **₹{(payoff-p['premium'])*25:+,.0f}**

Notice: even if Nifty had crashed to 18000, your max loss was capped at the ₹{p['premium']*25:,.0f} premium.
""")
        else:
            payoff = max(p['strike']-g['path'][-1],0)
            st.info(f"""
**You bought a PUT (strike {p['strike']:,}) for ₹{p['premium']}/unit.**
Nifty ended at {g['path'][-1]:,}.
Payoff = max({p['strike']:,} − {g['path'][-1]:,}, 0) = {payoff:,}
Net P&L = ({payoff} − {p['premium']}) × 25 = **₹{(payoff-p['premium'])*25:+,.0f}**

Notice: even if Nifty had rallied to 25000, your max loss was capped at the ₹{p['premium']*25:,.0f} premium.
""")
    with col2:
        st.success("""
**The ONE big idea from today:**

- **Futures** = symmetric. Same ₹ gain or loss per point, no limit either direction.
- **Options** = asymmetric. Your loss is CAPPED at the premium — but your gain can be large.

This single difference — **symmetric vs asymmetric payoff** — is the foundation
of EVERYTHING we'll build on this term: pricing, hedging, Greeks, strategies.

Next class: we put a NUMBER on that premium (₹150 — where does that come from?)
and start asking *why* options cost what they cost.
""")

    st.subheader("🗣️ Class Discussion")
    st.markdown("""
- Who went LONG and made money? Who went SHORT and made money? Why might HALF the class be wrong?
- Did anyone buy a CALL or PUT? How did the ₹150 premium change your outcome vs futures?
- If you could replay this, what would you choose — and why?
""")
