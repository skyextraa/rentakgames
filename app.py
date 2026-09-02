from flask import Flask, render_template, jsonify, request
import urllib.parse

app = Flask(__name__)

# ==============================
# RENTAKGAMES SETTINGS
# ==============================
# CHANGE THESE TWO VALUES BEFORE PUBLISHING.
UPI_ID = "naqvidaniyal@fam"
UPI_NAME = "RentakGames"
WHATSAPP_NUMBER = "918266858919"

GAMES = [
    {"id":"minecraft","name":"Minecraft","genre":"Adventure","rating":"4.9","prices":{3:39,15:99,30:149},
     "image":"https://minecraft.wiki/images/Minecraft_Java_%26_Bedrock_Edition_for_PC_horizontal_key_art.png",
     "type":"rental"},
    {"id":"gta5","name":"Grand Theft Auto V","genre":"Action","rating":"4.8","prices":{3:49,15:129,30:199},
     "image":"https://cdn.cloudflare.steamstatic.com/steam/apps/271590/header.jpg",
     "type":"rental"},
]

@app.route("/")
def home():
    return render_template("index.html", games=GAMES)


@app.route("/robots.txt")
def robots():
    return ("User-agent: *\nAllow: /\nSitemap: " + request.url_root.rstrip("/") + "/sitemap.xml\n", 200, {"Content-Type": "text/plain; charset=utf-8"})

@app.route("/sitemap.xml")
def sitemap():
    base = request.url_root.rstrip("/")
    xml = "<?xml version=\"1.0\" encoding=\"UTF-8\"?>" + f"<urlset xmlns=\"http://www.sitemaps.org/schemas/sitemap/0.9\"><url><loc>{base}/</loc><changefreq>weekly</changefreq><priority>1.0</priority></url><url><loc>{base}/checkout</loc><changefreq>monthly</changefreq><priority>0.6</priority></url></urlset>"
    return (xml, 200, {"Content-Type": "application/xml; charset=utf-8"})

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
        item_type = item.get("type", "rental")
        price = int(item.get("price", 0))
        total += price
        if item_type == "sale":
            lines.append(f"• {name} — Purchase — ₹{price}")
        else:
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

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
