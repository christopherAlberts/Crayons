"""
Crayons — Flask server that runs ImageProcessor operations from marilyn_v3.py.
Serves the web app and exposes POST /api/process for image effects.
"""

import os
import sys
import tempfile
import shutil
from io import BytesIO

from flask import Flask, request, send_file, jsonify, send_from_directory

# Import ImageProcessor from the Marilyn scripts
from marilyn_v3 import ImageProcessor

app = Flask(__name__, static_folder=".", static_url_path="")
app.config["MAX_CONTENT_LENGTH"] = 16 * 1024 * 1024  # 16 MB max upload

# Operations that the frontend can request
OPERATIONS = {
    "mirror": lambda p, q: p.create_mirrored_image(q.get("num_flips", 1)),
    "flipVertical": lambda p, q: p.flip_vertical(),
    "rotateLeft": lambda p, q: p.rotate_image_left(),
    "rotateRight": lambda p, q: p.rotate_image_right(),
    "shuffleColumns": lambda p, q: p.slice_and_shuffle_columns(
        int(q.get("num_columns", 10))
    ),
    "palette": lambda p, q: p.add_palette_to_image(
        int(q.get("num_colors", 6)),
        int(q.get("palette_size", 80)),
        q.get("position", "bottom"),
    ),
    "border": lambda p, q: p.add_border(
        q.get("border_color", "white"),
        int(q.get("border_width", 20)),
        text=q.get("text", ""),
        text_size=int(q.get("text_size", 30)),
        bold=q.get("bold", False),
        text_color=q.get("text_color", "black"),
    ),
    "pixelate": lambda p, q: p.pixelate_region(
        int(q.get("block_size", 12)),
    ),
}


def run_operation(input_path, operation, params):
    """Run one ImageProcessor operation and return the output image path."""
    processor = ImageProcessor(input_path)
    if operation not in OPERATIONS:
        raise ValueError(f"Unknown operation: {operation}")
    OPERATIONS[operation](processor, params)
    return processor.current_image


@app.route("/")
def index():
    return send_from_directory(".", "index.html")


@app.route("/<path:path>")
def static_files(path):
    return send_from_directory(".", path)


@app.route("/api/process", methods=["POST"])
def process():
    if "image" not in request.files:
        return jsonify({"error": "No image file"}), 400
    file = request.files["image"]
    if file.filename == "":
        return jsonify({"error": "No image selected"}), 400

    operation = (request.form.get("operation") or "").strip()
    if not operation:
        return jsonify({"error": "Missing operation"}), 400

    # Optional JSON params
    import json
    params = {}
    if request.form.get("params"):
        try:
            params = json.loads(request.form.get("params"))
        except json.JSONDecodeError:
            pass

    original_cwd = os.getcwd()
    temp_dir = None
    try:
        temp_dir = tempfile.mkdtemp()
        input_path = os.path.join(temp_dir, "input.png")
        file.save(input_path)

        os.chdir(temp_dir)
        output_path = run_operation(input_path, operation, params)

        if not os.path.isfile(output_path):
            return jsonify({"error": "Processing produced no output"}), 500

        with open(output_path, "rb") as f:
            image_bytes = f.read()

        # Processor saves as JPG
        return send_file(
            BytesIO(image_bytes),
            mimetype="image/jpeg",
            as_attachment=False,
            download_name="result.jpg",
        )
    except ValueError as e:
        return jsonify({"error": str(e)}), 400
    except Exception as e:
        return jsonify({"error": str(e)}), 500
    finally:
        os.chdir(original_cwd)
        if temp_dir and os.path.isdir(temp_dir):
            try:
                shutil.rmtree(temp_dir)
            except OSError:
                pass


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=True)
