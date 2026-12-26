"""Exposure-normalized driver risk factors and fleet percentile ranking."""

def analyze(data):
    rows=[]
    for session in data["sessions"]:
        samples=session["samples"]
        if not samples: raise ValueError("Empty driving session")
        excess=sum(max(0,r["speed_kmh"]-r["limit_kmh"]) for r in samples)
        braking=sum(r["acceleration_ms2"]<-3 for r in samples)
        speeding=sum(r["speed_kmh"]>r["limit_kmh"] for r in samples)
        exposure=len(samples)
        risk=excess/exposure+10*braking/exposure
        rows.append({"driver":session["driver"],"exposure":exposure,"speeding_rate":speeding/exposure,
                     "harsh_braking_rate":braking/exposure,"risk":round(risk,2)})
    rows.sort(key=lambda x:(x["risk"],x["driver"]))
    for i,row in enumerate(rows):
        row["risk_rank"]=i+1
    return {"drivers":rows,"highest_risk":rows[-1]["driver"] if rows else None}
