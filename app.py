import os, numpy as np, pandas as pd, streamlit as st
from aquazero.data import load_dataset
from aquazero.agents import load_ai
from aquazero.game import GameSession
from aquazero.env import A, LO, HI
ROOT = os.path.dirname(__file__); RES = os.path.join(ROOT, "results")
st.set_page_config(page_title="AquaZero – Irrigation Master", page_icon="🌾", layout="wide")
st.title("🌾 AquaZero – Irrigation Master")
st.warning("SIMULATED paddy farm. Synthetic weather, uncalibrated prototype model – not real field data.")

@st.cache_resource
def get_data(): return load_dataset()
@st.cache_resource
def get_ai(): return load_ai(os.path.join(RES, "models"))
D = get_data(); ai_name, ai_pol = get_ai()
tab_game, tab_res, tab_basin, tab_about = st.tabs(["🎮 Play the game", "📊 Project results", "🌊 Basin extension", "ℹ️ About / RL concepts"])

with tab_game:
    c1, c2, c3 = st.columns([2, 2, 1])
    sc = c1.selectbox("Weather scenario", ["normal", "low", "drought", "hot"], format_func=lambda x: dict(normal="Normal rainfall", low="Low rainfall", drought="Severe drought", hot="High temperature")[x])
    pool = [w for w in D["test"] if w["scenario"] == sc]; idx = c2.number_input(f"Unseen season (0–{len(pool)-1})", 0, len(pool) - 1, 0)
    if c3.button("New game", type="primary") or "g" not in st.session_state or st.session_state.get("key") != (sc, idx):
        st.session_state.g = GameSession(pool[idx], ai_pol, ai_name or "AI"); st.session_state.key = (sc, idx); st.session_state.hint = ""
    g = st.session_state.g
    st.caption("Goal: keep the water depth inside the green band for the current growth stage while using as little water as possible. Score = yield index − 0.05 × water (L).")
    s = g.state(); m = st.columns(6)
    m[0].metric("Day", f"{s['day']}/120"); m[1].metric("Stage", s["stage"]); m[2].metric("Water depth", f"{s['depth']:.0f} mm", help=f"Target band {s['band'][0]} to {s['band'][1]} mm")
    m[3].metric("Rain forecast", "Yes ☔" if s["rain_forecast"] else "No"); m[4].metric("Water used", f"{s['water_used']:.0f} L"); m[5].metric("Score", f"{s['score']:.1f}")
    st.progress(min(1.0, s["day"] / 120)); st.info(f"Target band now: **{s['band'][0]} to {s['band'][1]} mm**  ·  reservoir {s['reservoir_pct']:.0f}%  ·  temp {s['temp']:.1f} °C  ·  yield index {s['yield_idx']:.1f}")
    if not g.over:
        st.subheader("Your decision (every 6 hours)")
        b = st.columns(4); chosen = None
        for i, col in enumerate(b):
            if col.button(f"💧 {A[i]} mm", key=f"a{i}", use_container_width=True): chosen = i
        d1, d2, d3 = st.columns(3)
        rep = d1.selectbox("Repeat for a whole day (4 steps)", ["—"] + [f"{x} mm" for x in A])
        if d1.button("Apply for 1 day") and rep != "—":
            for _ in range(4):
                if not g.over: g.step(A.index(int(rep.split()[0])))
            st.rerun()
        if d2.button("🤖 Ask AI for advice"):
            r = g.recommend(); st.session_state.hint = r[1] if r else "No trained AI found – run run_experiments.py first."
        if d3.button("⏩ Let AI finish the season"):
            while not g.over: g.step(g.recommend()[0] if g.ai else 0)
            st.rerun()
        if st.session_state.hint: st.success(st.session_state.hint)
        if chosen is not None: g.step(chosen); st.session_state.hint = ""; st.rerun()
    H = g.history()
    if len(H):
        H["day_f"] = H.step / 4; st.line_chart(H.set_index("day_f")[["depth"]], height=220)
        st.caption("Field water depth (mm). Below the band = crop stress; far above = wasted water.")
    for mgs in g.msgs[-3:]: st.error("Safety layer: " + mgs)
    if g.over:
        st.balloons(); st.subheader("🏆 Final leaderboard (same weather)"); st.dataframe(g.compare().round(1), use_container_width=True)
        st.write("Reading: a high **score** means high yield with little water. Compare yourself with the fixed schedule, the AWD rule and the RL agent.")

with tab_res:
    p = os.path.join(RES, "summary.csv")
    if not os.path.exists(p): st.info("Run `python run_experiments.py` to generate results.")
    else:
        st.markdown(open(os.path.join(RES, "RESULTS.md")).read().split("## Figures")[0])
        for f in ["learning_curves", "comparison", "scenario_comparison", "season_example", "ablation"]:
            fp = os.path.join(RES, "figures", f + ".png")
            if os.path.exists(fp): st.image(fp, use_container_width=True)

with tab_basin:
    import aquazero.basin as B
    st.markdown("**Hierarchical extension:** hills → reservoir → canal → 4 paddy fields. A tabular Q-learning agent chooses the weekly reservoir release. Toy model, simulated.")
    bs = st.selectbox("Basin weather", list(B.SC), key="bsc"); seed = st.number_input("Seed", 0, 99999, 7777, key="bseed")
    @st.cache_resource(show_spinner="Training reservoir agent…")
    def basin_agent(): return B.train("q", 6000, decay=.999)[0]
    Qb = basin_agent(); POL = {"Fixed release": B.fixed, "Demand-following rule": B.demand, "RL release agent": lambda b: B.greedy(Qb, b.obs())}
    pn = st.selectbox("Policy", list(POL)); bb = B.run(POL[pn], int(seed), bs); L = pd.DataFrame(bb.log).set_index("week")
    k = st.columns(4); k[0].metric("Yield index", f"{bb.yield_idx():.1f}"); k[1].metric("Stress field-days", bb.stress_days()); k[2].metric("Released", f"{bb.rel:.0f}"); k[3].metric("Spilled", f"{bb.spill:.0f}")
    a1, a2 = st.columns(2); a1.line_chart(L[["storage"]]); a2.bar_chart(L[["inflow", "release"]])

with tab_about:
    st.markdown("""
**RL formulation (field level).** *State:* water depth, depth relative to the growth-stage band, stage, rain forecast, temperature, reservoir left, last action, day.
*Actions:* irrigate 0 / 5 / 10 / 15 mm every 6 h. *Reward:* + in-band bonus − water cost − stress − excess ponding − overflow. *Episode:* 120 days = 480 decisions.

**Algorithms.** Q-learning and SARSA (tabular, 80 states) and **DQN / Double DQN** (neural network, replay buffer, target network, Huber loss) – deep RL implemented from scratch in NumPy.
**Safety.** A separate safety layer blocks irrigation when the reservoir budget is gone or the field is already too wet; the agent cannot bypass it.
**Evaluation.** Training on 400 synthetic weather seasons, testing on 100 unseen seasons, several random seeds, paired t-tests against the AWD rule baseline.
**Honest limits.** Synthetic weather, uncalibrated water/yield model, perfect 1-day rain forecast, one plot per treatment. PPO and multi-agent RL are future work.""")
