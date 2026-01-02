from flask import Flask, request, jsonify
import requests

app = Flask(__name__)

@app.route("/price")
def price():
    title = request.args.get("title")
    if not title:
        return jsonify({"error": "missing title"}), 400

    headers = {
        "User-Agent": "Mozilla/5.0",
        "Accept": "application/json"
    }

    # 1. Autocomplete
    search_url = f"https://gg.deals/autocomplete/?search={title.replace(' ', '+')}"
    search_data = requests.get(search_url, headers=headers).json()

    if not search_data:
        return jsonify({"error": "game not found"}), 404

    slug = search_data[0]["slug"]
    game_title = search_data[0]["title"]

    # 2. Prices
    prices_url = f"https://gg.deals/game/ajax-prices/?game={slug}"
    prices_data = requests.get(prices_url, headers=headers).json()

    offers = prices_data.get("offers", [])

    results = []
    for offer in offers:
        results.append({
            "store": offer.get("shop", {}).get("name"),
            "price": offer.get("price_new"),
            "discount": offer.get("discount"),
            "link": offer.get("url")
        })

    return jsonify({
        "title": game_title,
        "slug": slug,
        "offers": results
    })