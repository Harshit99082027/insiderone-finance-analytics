import numpy as np, pandas as pd, json, pathlib
rng=np.random.default_rng(42)
base=pathlib.Path.home()/"workspace/goals/finance-analytics-job-hunt-20l-in-hand-target/hidden_files/wellfound-projects/insiderone"
# P1 unit economics 12 months channels
months=pd.period_range("2026-01",periods=12,freq="M").astype(str)
rows=[]
for m in months:
 for ch,cac,conv in [("Organic",18,.34),("Campus",42,.41),("Paid Social",96,.22),("Referral",27,.48)]:
  signups=int(rng.normal(4200,500)*(1.6 if ch=="Organic" else 1))
  completions=int(signups*conv*rng.normal(1,.05)); hires=int(completions*rng.normal(.09,.01))
  cloud=signups*rng.normal(6.2,.4); ai=completions*rng.normal(11,.8); email=signups*rng.normal(1.4,.1)
  spend=signups*cac+cloud+ai+email
  rows.append(dict(month=m,channel=ch,signups=signups,completions=completions,hires=hires,spend=round(spend),cloud=round(cloud),ai=round(ai),email=round(email)))
df=pd.DataFrame(rows); df.to_csv(base/"01-unit-economics-cost-per-signup-completion-hire/outputs/simulated_monthly_unit_economics.csv",index=False)
g=df.groupby("channel").sum(numeric_only=True); g["cost_per_signup"]=g.spend/g.signups; g["cost_per_completion"]=g.spend/g.completions; g["cost_per_hire"]=g.spend/g.hires
g.round(2).to_csv(base/"01-unit-economics-cost-per-signup-completion-hire/outputs/channel_summary.csv")
tot=df.sum(numeric_only=True)
m1=dict(signups=int(tot.signups),completions=int(tot.completions),hires=int(tot.hires),spend=int(tot.spend),
 cps=round(tot.spend/tot.signups,2),cpc=round(tot.spend/tot.completions,2),cph=round(tot.spend/tot.hires),
 paid_cph=round(g.loc["Paid Social","cost_per_hire"]),ref_cph=round(g.loc["Referral","cost_per_hire"]),
 ai_share=round(100*tot.ai/tot.spend,1),cloud_share=round(100*tot.cloud/tot.spend,1))
# scenario shift 20% paid spend to referral
shift=0.2*g.loc["Paid Social","spend"]; extra_hires=shift/g.loc["Referral","cost_per_hire"]-shift/g.loc["Paid Social","cost_per_hire"]
m1["scenario_extra_hires"]=round(extra_hires); m1["scenario_hire_uplift_pct"]=round(100*extra_hires/tot.hires,1)
json.dump(m1,open(base/"01-unit-economics-cost-per-signup-completion-hire/outputs/simulated_metrics.json","w"),indent=2)
# P2 cash runway scenarios 18m
scen={}
for name,growth,burn0 in [("Base",.07,1850000),("Upside",.11,1750000),("Downside",.03,2050000)]:
 cash=28000000; rev=420000; out=[]
 for i in range(18):
  rev*= (1+growth); burn=burn0*(1.015**i); net=rev-burn; cash+=net
  out.append(dict(month=i+1,revenue=round(rev),burn=round(burn),net=round(net),cash=round(cash)))
 scen[name]=out
 pd.DataFrame(out).to_csv(base/f"02-cash-runway-scenario-model/outputs/{name.lower()}_scenario.csv",index=False)
def runway(out):
 for r in out:
  if r["cash"]<0: return r["month"]
 return ">18"
m2={k:dict(runway_months=runway(v),cash_m12=v[11]["cash"],cash_m18=v[17]["cash"],rev_m12=v[11]["revenue"]) for k,v in scen.items()}
# sensitivity: cut burn 10%
cash=28000000; rev=420000
for i in range(18):
 rev*=1.07; cash+=rev-1850000*.9*(1.015**i)
m2["burn_cut_10_cash_m18"]=round(cash)
json.dump(m2,open(base/"02-cash-runway-scenario-model/outputs/simulated_metrics.json","w"),indent=2)
# P3 expenses subscriptions reconciliation
tools=[("Cloud hosting",185000),("AI processing API",142000),("Email delivery",38000),("Analytics",24000),("Design tools",18000),("CRM",21000),("Video calls",9000),("Code hosting",12000),("Support desk",16000),("Unused legacy tool",14500),("Duplicate seat bundle",9800),("Old monitoring",11200)]
rows=[]
for name,amt in tools:
 for mo in range(1,7):
  charged=amt*rng.normal(1,.02); receipt=charged if rng.random()>.12 else 0
  rows.append(dict(month=mo,tool=name,charged=round(charged),receipt=round(receipt),matched=receipt>0))
edf=pd.DataFrame(rows); edf.to_csv(base/"03-expense-subscription-reconciliation/outputs/simulated_expenses.csv",index=False)
unmatched=edf[~edf.matched]
unused=["Unused legacy tool","Duplicate seat bundle","Old monitoring"]
monthly_waste=sum(a for n,a in tools if n in unused)
m3=dict(total_charged=int(edf.charged.sum()),unmatched_count=len(unmatched),unmatched_value=int(unmatched.charged.sum()),
 unmatched_pct=round(100*unmatched.charged.sum()/edf.charged.sum(),1),monthly_waste=monthly_waste,annual_waste=monthly_waste*12,
 tools=len(tools),months=6)
json.dump(m3,open(base/"03-expense-subscription-reconciliation/outputs/simulated_metrics.json","w"),indent=2)
print(m1); print(m2); print(m3)
