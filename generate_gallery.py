import os
import sys
from PIL import Image


def create_thumbnail(image_path, thumbnail_dir, size=(200, 200)):
    """
    Create a thumbnail from an equirectangular image by cropping the center and resizing.
    """
    try:
        img = Image.open(image_path)
        width, height = img.size
        # Crop a square from the center, assuming equirectangular (2:1) or adjusting otherwise
        if width > height:
            left = (width - height) / 2
            top = 0
            right = left + height
            bottom = height
        else:
            left = 0
            top = (height - width) / 2
            right = width
            bottom = top + width
        img_cropped = img.crop((left, top, right, bottom))
        img_thumbnail = img_cropped.resize(size, Image.LANCZOS)
        thumbnail_filename = os.path.basename(image_path)
        thumbnail_path = os.path.join(thumbnail_dir, thumbnail_filename)
        img_thumbnail.save(thumbnail_path)
        return thumbnail_filename
    except Exception as e:
        print(f"Error creating thumbnail for {image_path}: {e}")
        return None


def generate_html(directory, image_files):
    """
    Generate an HTML file with a gallery of thumbnails and a Pannellum viewer.
    """
    html_content = """
<!DOCTYPE html>
<html>
<head>
    <title>Spherical Photo Gallery</title>
    <link rel="stylesheet" href="https://cdn.pannellum.org/2.5/pannellum.css"/>
    <script src="https://cdn.pannellum.org/2.5/pannellum.js"></script>
    <style>
        #gallery {
            display: flex;
            flex-wrap: wrap;
            justify-content: center;
        }
        .thumbnail {
            width: 200px;
            height: 200px;
            margin: 10px;
            cursor: pointer;
            object-fit: cover;
        }
        #viewer {
            width: 100%;
            height: 80vh;
            display: none;
            margin-top: 20px;
        }
    </style>
</head>
<body>
    <div id="gallery"></div>
    <div id="viewer"></div>
    <script>
        var viewer = pannellum.viewer('viewer', {
            "type": "equirectangular",
            "panorama": "",
            "autoLoad": true
        });

        function loadImage(imagePath) {
            viewer.setPanorama(imagePath);
            document.getElementById('viewer').style.display = 'block';
            window.scrollTo(0, document.getElementById('viewer').offsetTop);
        }

        var images = [""" + ",".join([f"'{f}'" for f in image_files]) + """];
        var batchSize = 10;
        var currentIndex = 0;
        var gallery = document.getElementById('gallery');

        function loadMore() {
            var end = Math.min(currentIndex + batchSize, images.length);
            for (var i = currentIndex; i < end; i++) {
                var img = images[i];
                var thumb = document.createElement('img');
                thumb.src = 'thumbnails/' + img;
                thumb.className = 'thumbnail';
                thumb.onclick = function() { loadImage(this.getAttribute('data-full')); };
                thumb.setAttribute('data-full', img);
                gallery.appendChild(thumb);
            }
            currentIndex = end;
        }

        // Load initial batch
        loadMore();

        // Infinite scrolling
        window.onscroll = function() {
            if ((window.innerHeight + window.scrollY) >= document.body.offsetHeight - 100) {
                loadMore();
            }
        };
    </script>
</body>
</html>
"""
    html_path = os.path.join(directory, 'index.html')
    with open(html_path, 'w') as f:
        f.write(html_content)
    print(f"Generated HTML file at: {html_path}")


def main(directory):
    """
    Main function to process the directory and generate the photo page.
    """
    # Validate directory
    if not os.path.isdir(directory):
        print(f"Error: '{directory}' is not a valid directory.")
        sys.exit(1)

    # Get list of image files
    valid_extensions = ('.jpg', '.jpeg', '.png')
    image_files = [f for f in os.listdir(directory)
                   if f.lower().endswith(valid_extensions)]

    if not image_files:
        print(f"Error: No images found in '{directory}'.")
        sys.exit(1)

    # Create thumbnails directory
    thumbnail_dir = os.path.join(directory, 'thumbnails')
    os.makedirs(thumbnail_dir, exist_ok=True)

    # Generate thumbnails
    thumbnail_files = []
    for image_file in image_files:
        image_path = os.path.join(directory, image_file)
        thumbnail_filename = create_thumbnail(image_path, thumbnail_dir)
        if thumbnail_filename:
            thumbnail_files.append(image_file)  # Use original filename for consistency
    print(f"Processed {len(thumbnail_files)} images.")

    # Generate the HTML page
    generate_html(directory, thumbnail_files)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python script.py <directory_path>")
        sys.exit(1)
    directory = sys.argv[1]
    main(directory)