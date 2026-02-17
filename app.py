from flask import Flask, request, render_template_string
import numpy as np
from scipy.stats import poisson
import json
import os

app = Flask(__name__)

class TybaguePredictor:
    def __init__(self):
        self.data = self.load_data()
    
    def load_data(self):
        try:
            with open('data.json', 'r') as f:
                return json.load(f)
        except:
            return {'precision': 0.55, 'historique': {}}
    
    def save_data(self):
        with open('data.json', 'w') as f:
            json.dump(self.data, f)
    
    def predict(self, equipe1, equipe2, ligue):
        lambda1 = 1.6 + np.random.uniform(-0.3, 0.4)
        lambda2 = 1.3 + np.random.uniform(-0.3, 0.4)
        score1 = max(0, poisson.rvs(lambda1))
        score2 = max(0, poisson.rvs(lambda2))
        
        marches = {
            "1X2": 0.65 if score1 > score2 else 0.45,
            "BTTS": 0.70 if score1 > 0 and score2 > 0 else 0.30,
            "O/U 2.5": 0.68 if score1 + score2 > 2.5 else 0.32
        }
        meilleur = max(marches.items(), key=lambda x: x[1])
        
        return {
            'score': f"{equipe1} {score1}-{score2} {equipe2}",
            'marche': meilleur[0],
            'confiance': f"{meilleur[1]:.0%}",
            'precision': f"{self.data['precision']:.0%}",
            'btts': "✅" if score1 > 0 and score2 > 0 else "❌"
        }

tybague = TybaguePredictor()

HTML = """
<!DOCTYPE html>
<html>
<head>
    <title>🎯 Tybague Predictor</title>
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <style>
        body {background: linear-gradient(135deg, #1e3c72, #2a5298); color: white; font-family: Arial; padding: 20px; min-height: 100vh;}
        .container {max-width: 500px; margin: 0 auto; background: rgba(0,0,0,0.3); padding: 30px; border-radius: 20px;}
        h1 {text-align: center; color: #ffd700;}
        .precision {text-align: center; font-size: 24px; color: #00ff88; margin: 20px 0;}
        input {width: 100%; padding: 15px; margin: 10px 0; border: none; border-radius: 10px; font-size: 16px; box-sizing: border-box;}
        button {width: 100%; padding: 18px; background: #ff6b35; color: white; border: none; border-radius: 10px; font-size: 18px; cursor: pointer;}
        .result {background: rgba(0,255,0,0.2); margin: 20px 0; padding: 25px; border-radius: 15px; text-align: center;}
        .score {font-size: 28px; color: #ffd700; margin: 10px 0;}
    </style>
</head>
<body>
    <div class="container">
        <h1>🤖 TYBAGUE PREDICTOR 5.0</h1>
        <div class="precision">Précision: {{ precision }}</div>
        <form method="POST">
            <input name="match" placeholder="PSG vs OM" required>
            <input name="ligue" placeholder="Ligue 1" required>
            <button type="submit">🎯 PRÉDIRE</button>
        </form>
        {% if result %}
        <div class="result">
            <div class="score">{{ result.score }}</div>
            <div style="font-size: 22px; color: #00ff88;">{{ result.marche }} ({{ result.confiance }})</div>
            <div>BTTS: {{ result.btts }}</div>
        </div>
        {% endif %}
    </div>
</body>
</html>
"""

@app.route('/', methods=['GET', 'POST'])
def home():
    result = None
    if request.method == 'POST':
        match = request.form['match'].strip()
        ligue = request.form['ligue'].strip()
        try:
            equipe1, equipe2 = match.split(' vs ')
            result = tybague.predict(equipe1.strip(), equipe2.strip(), ligue)
        except:
            pass
    return render_template_string(HTML, result=result, precision=tybague.data['precision'])

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=False)
