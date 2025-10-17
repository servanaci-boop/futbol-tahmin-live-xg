import streamlit as st
import requests
import pandas as pd

# API-Football RapidAPI bilgileri
API_KEY = 'YOUR_API_KEY'  # kendi anahtarını buraya ekle
BASE_URL = 'https://api-football-v1.p.rapidapi.com/v3/'

HEADERS = {
    'X-RapidAPI-Key': API_KEY,
    'X-RapidAPI-Host': 'api-football-v1.p.rapidapi.com'
}

# Takım isimleri ve ID eşlemesi (örnek: Premier League)
teams = {
    "Arsenal": 42,
    "Chelsea": 49,
    "Liverpool": 40,
    "Manchester City": 50,
    "Manchester United": 33,
    "Tottenham": 47
}

# xG verisini çek
def get_xg(team_id, league_id=39, season=2025):
    url = f"{BASE_URL}teams/statistics"
    params = {'league': league_id, 'season': season, 'team': team_id}
    response = requests.get(url, headers=HEADERS, params=params)
    data = response.json()
    
    if not data.get('response'):
        return None
    
    stats = data['response']['fixtures']['goals']['expected'] if 'fixtures' in data['response'] else None
    if stats is None:
        return None
    return stats

# Tahmin fonksiyonu
def predict_match(home_name, away_name):
    home_id = teams.get(home_name)
    away_id = teams.get(away_name)
    
    if home_id is None or away_id is None:
        st.error("Takım bulunamadı. Lütfen geçerli takım girin.")
        return None
    
    home_xg = get_xg(home_id)
    away_xg = get_xg(away_id)
    
    if home_xg is None or away_xg is None:
        st.error("xG verisi bulunamadı.")
        return None
    
    # Tahmin hesaplama
    xg_diff = home_xg - away_xg
    over_under = "Üst 2.5" if (home_xg + away_xg) > 2.5 else "Alt 2.5"
    btts = "Evet" if home_xg > 1 and away_xg > 1 else "Hayır"
    home_score = round(home_xg, 1)
    away_score = round(away_xg, 1)
    
    if xg_diff > 0.5:
        winner = home_name
    elif xg_diff < -0.5:
        winner = away_name
    else:
        winner = "Beraberlik olasılığı yüksek"
    
    return {
        "Ev Takımı": home_name,
        "Dep Takımı": away_name,
        "Ev xG": home_xg,
        "Dep xG": away_xg,
        "Üst/Alt 2.5": over_under,
        "BTTS": btts,
        "Beklenen Skor": f"{home_score}-{away_score}",
        "xG Farkı": round(xg_diff, 2),
        "Tahmin": winner
    }

# Streamlit arayüzü
st.title("⚽ Canlı xG Destekli Düşük Riskli Tahmin")

home = st.selectbox("Ev sahibi takım", list(teams.keys()))
away = st.selectbox("Deplasman takım", list(teams.keys()))

if st.button("Tahmin Al"):
    if home == away:
        st.error("Ev ve deplasman takımları aynı olamaz.")
    else:
        result = predict_match(home, away)
        if result:
            df = pd.DataFrame([result])
            st.dataframe(df)
            csv = df.to_csv(index=False).encode('utf-8')
            st.download_button("CSV İndir", csv, "match_prediction_live.csv", "text/csv")
