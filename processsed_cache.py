import os
import fastf1
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np



CACHE_DIR= "processed_cache"
os.makedirs("f1_cache", exist_ok=True)
fastf1.Cache.enable_cache("f1_cache")
os.makedirs("processed_cache", exist_ok=True)

#Function for race,year and session type
def get_race_data(year, race , session="R"):
    path = f"{CACHE_DIR}/{year}_{race}_{session}.parquet"

    if os.path.exists(path):
        return pd.read_parquet(path)

    ses = fastf1.get_session(year, race, session)
    ses.load  (telemetry=False, weather=False,messages=False)
    laps = ses.laps.pick_quicklaps().copy()

    df = laps[["Driver", "LapNumber", "LapTime", "Compound", "TyreLife", "Stint", "TrackStatus"]].copy()
    df["LapTimeSec"] = df["LapTime"].dt.total_seconds()
    df["race"] = race
    df["year"] = year
    df = df.drop(columns=["LapTime"])

    df.to_parquet(path)
    return df

race = ["Bahrain", "saudi-Arabia", "Australia", "Japan", "China", "Miami", "Monaco", "Spain"]
all_data = pd.concat(
    [get_race_data(2024, r) for r in race],
    ignore_index=True
)

#Clean the trackstatus and giving info only of perfect laps
#print("Before:",len(all_data))
clean = all_data[all_data["TrackStatus"] == "1" ].copy()
#print("After Track Status: ", len(clean))

clean = clean.dropna(subset=["LapTimeSec","TyreLife"])
#print("After missing value: ", len(clean))

clean = clean[clean["Compound"].isin(["SOFT", "MEDIUM", "HARD"])]
#print("after dry tyre: ", len(clean))

clean = clean[clean["LapNumber"]>1 ]
#print("after dropping 1:", len(clean))

clean = clean.reset_index(drop=True)
#print(clean["TrackStatus"].unique())
#print(clean["Compound"].unique())

#Fuel correction
Fuel_Effect = 0.055
clean["FuelCorrectedTime"] = clean["LapTimeSec"] + clean["LapNumber"] * Fuel_Effect

print(clean[["LapNumber", "LapTimeSec", "FuelCorrectedTime"] ].head(10))


#degradation model 

results = []

for race_name in clean["race"].unique():
    for compound_name in ["SOFT", "MEDIUM", "HARD"]:
        group = clean[(clean["race"] == race_name) & (clean["Compound"] == compound_name)].copy()

        if len(group) < 30:
            continue

        a , b , c = np.polyfit(group["TyreLife"], group["FuelCorrectedTime"], 2)
        results.append({"race": race_name, "compound": compound_name,
                        "a": a, "b": b, "laps": len(group)})

results_df = pd.DataFrame(results)
print(results_df)

plt.style.use("dark_background")
tyre_color = {"SOFT": "red", "MEDIUM": "yellow", "HARD": "white"}
races = results_df["race"].unique()
x = np.arange(len(races))
width = 0.25

for i, compound_name in enumerate(tyre_color):
    subset = results_df[results_df["compound"] == compound_name]
    subset = subset.set_index("race").reindex(races)
    plt.bar(x + i * width, subset["a"], width, color=tyre_color[compound_name], label=compound_name)

plt.xticks(x + width, races, rotation=45)
plt.ylabel("Curvature a (a as per squared)")
plt.title("Tyre fall-off (curvature) by race and compound")
plt.legend()
plt.tight_layout()
plt.show()

