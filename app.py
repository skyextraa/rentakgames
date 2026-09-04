from flask import Flask, render_template, jsonify, request, abort
import urllib.parse
from datetime import date

app = Flask(__name__)

UPI_ID = "naqvidaniyal@fam"
UPI_NAME = "RentakGames"
WHATSAPP_NUMBER = "918266858919"
SITE_NAME = "RentakGames"
SITE_DESCRIPTION = "RentakGames offers game rental information and rental options for GTA V and Minecraft Java Edition."

GAMES = [
    {
        "id": "minecraft",
        "slug": "minecraft",
        "name": "Minecraft Java Edition",
        "short_name": "Minecraft",
        "genre": "Adventure / Sandbox",
        "rating": "4.9",
        "prices": {3: 39, 15: 99, 30: 149},
        "image": "https://minecraft.wiki/images/Minecraft_Java_%26_Bedrock_Edition_for_PC_horizontal_key_art.png",
        "type": "rental",
        "description": "Minecraft Java Edition is a sandbox game built around exploration, crafting, building and survival. Check the available rental durations and pricing on RentakGames.",
        "keywords": "Minecraft rental, Minecraft Java rental, Minecraft rental India, rent Minecraft online"
    },
    {
        "id": "gta5",
        "slug": "gta-5",
        "name": "Grand Theft Auto V",
        "short_name": "GTA V",
        "genre": "Action / Open World",
        "rating": "4.8",
        "prices": {3: 49, 15: 129, 30: 199},
        "image": "https://cdn.cloudflare.steamstatic.com/steam/apps/271590/header.jpg",
        "type": "rental",
        "description": "Grand Theft Auto V is an open-world action game. Check the available rental durations and pricing on RentakGames.",
        "keywords": "GTA 5 rental, GTA V rental, GTA 5 rental India, rent GTA 5 online"
    },
]

GAME_BY_SLUG = {g["slug"]: g for g in GAMES}


def canonical(path="/"):
    return request.url_root.rstrip("/") + (path if path.startswith("/") else "/" + path)


@app.route("/")
def home():
    return render_template(
        "index.html",
        games=GAMES,
        site_name=SITE_NAME,
        site_description=SITE_DESCRIPTION,
        canonical_url=canonical("/"),
        year=date.today().year,
    )


@app.route("/games/<slug>")
def game_page(slug):
    game = GAME_BY_SLUG.get(slug)
    if not game:
        abort(404)
    return render_template(
        "game.html",
        game=game,
        games=GAMES,
        site_name=SITE_NAME,
        canonical_url=canonical("/games/" + game["slug"]),
        year=date.today().year,
    )


@app.route("/robots.txt")
def robots():
    base = request.url_root.rstrip("/")
    text = f"User-agent: *\nAllow: /\nDisallow: /checkout\nDisallow: /api/\nSitemap: {base}/sitemap.xml\n"
    return (text, 200, {"Content-Type": "text/plain; charset=utf-8"})


@app.route("/sitemap.xml")
def sitemap():
    base = request.url_root.rstrip("/")
    urls = [base + "/"] + [base + "/games/" + g["slug"] for g in GAMES]
    parts = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for url in urls:
        priority = "1.0" if url == base + "/" else "0.8"
        parts.append(f"<url><loc>{url}</loc><changefreq>weekly</changefreq><priority>{priority}</priority></url>")
    parts.append("</urlset>")
    return ("".join(parts), 200, {"Content-Type": "application/xml; charset=utf-8"})


@app.route("/checkout")
def checkout_page():
    return render_template("checkout.html", upi_id=UPI_ID, upi_name=UPI_NAME)


@app.route("/api/upi")
def upi():
    amount = float(request.args.get("amount", "0"))
    uri = "upi://pay?" + urllib.parse.urlencode({
        "pa": UPI_ID,
        "pn": UPI_NAME,
        "am": f"{amount:.2f}",
        "cu": "INR"
    })
    return jsonify({"upi_id": UPI_ID, "name": UPI_NAME, "uri": uri})


@app.route("/api/whatsapp", methods=["POST"])
def whatsapp():
    data = request.get_json(force=True)
    lines = []
    total = 0
    for item in data.get("items", []):
        name = item.get("name", "Game")
        price = int(item.get("price", 0))
        total += price
        days = int(item.get("days", 0))
        lines.append(f"• {name} — {days} days — ₹{price}")

    name = data.get("customer_name", "Customer")
    phone = data.get("phone", "Not provided")
    message = (
        "Hello RentakGames!\n\n"
        "I want to rent:\n" + "\n".join(lines) +
        f"\n\nTotal: ₹{total}\nName: {name}\nMobile: {phone}"
        "\n\nI have completed the UPI payment. Please send my rental instructions."
    )
    return jsonify({
        "url": "https://wa.me/" + WHATSAPP_NUMBER + "?text=" + urllib.parse.quote(message)
    })


@app.errorhandler(404)
def not_found(error):
    return render_template("404.html"), 404


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
