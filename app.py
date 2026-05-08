from flask import Flask, render_template, request, jsonify
from analytics_engine import get_bi_metrics

app = Flask(__name__)

@app.route('/')
def index():
    metrics = get_bi_metrics()
    return render_template('index.html', metrics=metrics)

@app.route('/api/simulate', methods=['POST'])
def simulate():
    data = request.json
    price_mod = float(data.get('price_mod', 1.0))
    cost_mod = float(data.get('cost_mod', 1.0))
    
    metrics = get_bi_metrics(price_mod=price_mod, cost_mod=cost_mod)
    return jsonify(metrics)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=3000, debug=True)
