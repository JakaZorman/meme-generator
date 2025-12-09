import os
import time
from flask import Flask, render_template, request, redirect, url_for
from PIL import Image, ImageDraw, ImageFont

app = Flask(__name__)

MEME_FOLDER = os.path.join("static", "memes")
os.makedirs(MEME_FOLDER, exist_ok=True)


def get_font(img_height: int):
    size = max(int(img_height / 12), 20)
    try:
        font_path = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
        return ImageFont.truetype(font_path, size=size)
    except Exception:
        return ImageFont.load_default()


def draw_text_with_outline(draw, text, position, font):
    x, y = position
    for dx in [-2, -1, 0, 1, 2]:
        for dy in [-2, -1, 0, 1, 2]:
            draw.text((x + dx, y + dy), text, font=font, fill="black")
    draw.text((x, y), text, font=font, fill="white")


@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        uploaded_file = request.files.get("image")
        top_text = request.form.get("top_text", "").strip()
        bottom_text = request.form.get("bottom_text", "").strip()

        if not uploaded_file or uploaded_file.filename == "":
            return render_template("index.html", error="Prosim izberi sliko.")

        try:
            img = Image.open(uploaded_file.stream).convert("RGB")
        except Exception:
            return render_template("index.html", error="Neveljavna slikovna datoteka.")

        draw = ImageDraw.Draw(img)
        font = get_font(img.height)

        def fit_text_to_width(text, max_width, start_font):
            font = start_font
            bbox = draw.textbbox((0, 0), text, font=font)
            text_width = bbox[2] - bbox[0]

            while text_width > max_width and font.size > 10:
                font = ImageFont.truetype(font.path, size=font.size - 2) if hasattr(font, "path") else font
                bbox = draw.textbbox((0, 0), text, font=font)
                text_width = bbox[2] - bbox[0]

            return font, bbox

        if top_text:
            max_width = int(img.width * 0.9)
            font, bbox = fit_text_to_width(top_text, max_width, font)
            w = bbox[2] - bbox[0]
            h = bbox[3] - bbox[1]
            x = (img.width - w) / 2
            y = 10
            draw_text_with_outline(draw, top_text, (x, y), font)

        if bottom_text:
            max_width = int(img.width * 0.9)
            font_bottom, bbox = fit_text_to_width(bottom_text, max_width, font)
            w = bbox[2] - bbox[0]
            h = bbox[3] - bbox[1]
            x = (img.width - w) / 2
            margin = max(int(img.height * 0.03), 40)
            y = img.height - h - margin
            draw_text_with_outline(draw, bottom_text, (x, y), font_bottom)



        filename = f"meme_{int(time.time())}.jpg"
        save_path = os.path.join(MEME_FOLDER, filename)
        img.save(save_path)

        return redirect(url_for("show_meme", filename=filename))

    return render_template("index.html")


@app.route("/meme/<filename>")
def show_meme(filename):
    meme_url = url_for("static", filename=f"memes/{filename}")
    return render_template("meme.html", meme_url=meme_url)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
