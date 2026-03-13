
import os, random
import datetime
from PIL import Image, ImageOps, ImageDraw, ImageFont


def create_output_directory(image_path):
    base_name = os.path.splitext(os.path.basename(image_path))[0]
    timestamp = datetime.datetime.now().strftime('%Y-%m-%d_%H-%M-%S')
    directory_name = f"{base_name}_{timestamp}"
    os.makedirs(directory_name, exist_ok=True)
    return directory_name


def create_mirrored_image(image_path, num_flips, output_dir, phase):
    original = Image.open(image_path)
    result = original.copy()

    for i in range(num_flips):
        if i % 2 == 0:
            flipped = result.transpose(Image.FLIP_LEFT_RIGHT)
            new_width = result.width * 2
            new_image = Image.new('RGB', (new_width, result.height))
            new_image.paste(result, (0, 0))
            new_image.paste(flipped, (result.width, 0))
        else:
            flipped = result.transpose(Image.FLIP_TOP_BOTTOM)
            new_height = result.height * 2
            new_image = Image.new('RGB', (result.width, new_height))
            new_image.paste(result, (0, 0))
            new_image.paste(flipped, (0, result.height))

        result = new_image

    output_path = os.path.join(output_dir, f"phase_{phase}.jpg")
    result.save(output_path)
    print(f"Image saved as {output_path}")
    return output_path


def slice_and_shuffle_columns(image_path, num_columns, output_dir, phase):
    original = Image.open(image_path)
    width, height = original.size

    if num_columns < 1 or num_columns > width:
        raise ValueError("Number of columns must be between 1 and the image width.")

    column_width = width // num_columns
    columns = []

    for i in range(num_columns):
        left = i * column_width
        right = left + column_width if i != num_columns - 1 else width
        column = original.crop((left, 0, right, height))
        columns.append(column)

    reordered_columns = []
    left_index = 0
    right_index = num_columns - 1

    while left_index <= right_index:
        if left_index == right_index:
            reordered_columns.append(columns[left_index])
        else:
            reordered_columns.append(columns[left_index])
            reordered_columns.append(columns[right_index])
        left_index += 1
        right_index -= 1

    new_image = Image.new('RGB', (width, height))

    current_x = 0
    for col in reordered_columns:
        new_image.paste(col, (current_x, 0))
        current_x += col.width

    output_path = os.path.join(output_dir, f"phase_{phase}.jpg")
    new_image.save(output_path)
    print(f"Image saved as {output_path}")
    return output_path


def rotate_image_left(image_path, output_dir, phase):
    original = Image.open(image_path)
    rotated_image = original.rotate(90, expand=True)
    output_path = os.path.join(output_dir, f"phase_{phase}.jpg")
    rotated_image.save(output_path)
    print(f"Image saved as {output_path}")
    return output_path


def rotate_image_right(image_path, output_dir, phase):
    original = Image.open(image_path)
    rotated_image = original.rotate(-90, expand=True)
    output_path = os.path.join(output_dir, f"phase_{phase}.jpg")
    rotated_image.save(output_path)
    print(f"Image saved as {output_path}")
    return output_path


def combine_images(images, output_dir, phase):
    loaded_images = [Image.open(img) for img in images]
    widths, heights = zip(*(i.size for i in loaded_images))

    max_height = max(heights)
    resized_images = []
    for img in loaded_images:
        if img.height != max_height:
            new_width = int(img.width * (max_height / img.height))
            img = img.resize((new_width, max_height))
        resized_images.append(img)

    total_width = sum(img.width for img in resized_images)

    combined_image = Image.new('RGB', (total_width, max_height))

    x_offset = 0
    for img in resized_images:
        combined_image.paste(img, (x_offset, 0))
        x_offset += img.width

    output_path = os.path.join(output_dir, f"phase_{phase}.jpg")
    combined_image.save(output_path)
    print(f"Image saved as {output_path}")
    return output_path


def extract_color_palette(image_path, num_colors):
    from PIL import Image
    import numpy as np
    from sklearn.cluster import KMeans

    image = Image.open(image_path)
    image = image.convert('RGB')
    image_data = np.array(image).reshape(-1, 3)

    kmeans = KMeans(n_clusters=num_colors)
    kmeans.fit(image_data)
    colors = kmeans.cluster_centers_.astype(int)

    # Sort colors from dark to light
    colors = sorted(colors, key=lambda rgb: sum(rgb))

    return [tuple(color) for color in colors]


def create_palette_image(palette, width, height, orientation='horizontal'):
    if orientation == 'horizontal':
        palette_image = Image.new('RGB', (width, height))
        block_size = (width // len(palette), height)

        for i, color in enumerate(palette):
            block = Image.new('RGB', block_size, color)
            palette_image.paste(block, (i * block_size[0], 0))
    else:
        palette_image = Image.new('RGB', (width, height))
        block_size = (width, height // len(palette))

        for i, color in enumerate(palette):
            block = Image.new('RGB', block_size, color)
            palette_image.paste(block, (0, i * block_size[1]))

    return palette_image


def add_palette_to_image(image_path, output_dir, phase, num_colors, palette_size, position):
    original = Image.open(image_path)
    palette = extract_color_palette(image_path, num_colors)

    if position in ['top', 'bottom']:
        palette_image = create_palette_image(palette, original.width, palette_size, 'horizontal')
        combined_height = original.height + palette_image.height
        combined_image = Image.new('RGB', (original.width, combined_height))

        if position == 'top':
            combined_image.paste(palette_image, (0, 0))
            combined_image.paste(original, (0, palette_image.height))
        else:
            combined_image.paste(original, (0, 0))
            combined_image.paste(palette_image, (0, original.height))

    elif position in ['left', 'right']:
        palette_image = create_palette_image(palette, palette_size, original.height, 'vertical')
        combined_width = original.width + palette_image.width
        combined_image = Image.new('RGB', (combined_width, original.height))

        if position == 'left':
            combined_image.paste(palette_image, (0, 0))
            combined_image.paste(original, (palette_image.width, 0))
        else:
            combined_image.paste(original, (0, 0))
            combined_image.paste(palette_image, (original.width, 0))

    output_path = os.path.join(output_dir, f"phase_{phase}.jpg")
    combined_image.save(output_path)
    print(f"Image saved as {output_path}")
    return output_path


# def add_border(image_path, output_dir, phase, border_color, border_width):
#     from PIL import ImageOps
#
#     image = Image.open(image_path)
#
#     if border_color == 'black':
#         color = (0, 0, 0)
#     elif border_color == 'white':
#         color = (255, 255, 255)
#     else:
#         color = border_color  # Expecting an (R, G, B, A) or (R, G, B) tuple
#
#     bordered_image = ImageOps.expand(image, border=border_width, fill=color)
#
#     output_path = os.path.join(output_dir, f"phase_{phase}.jpg")
#     bordered_image.save(output_path)
#     print(f"Image saved as {output_path}")
#     return output_path

def add_border(image_path, output_dir, phase, border_color, border_width, text="", text_size=30, bold=False, text_color='black'):
    # Load the image
    image = Image.open(image_path)

    # Determine border color
    if border_color == 'black':
        color = (0, 0, 0)
    elif border_color == 'white':
        color = (255, 255, 255)
    else:
        color = border_color  # Expecting an (R, G, B, A) or (R, G, B) tuple

    # Add border to the image
    bordered_image = ImageOps.expand(image, border=border_width, fill=color)

    # Create a drawing context
    draw = ImageDraw.Draw(bordered_image)

    # Load a list of fonts (you can add more fonts as needed)
    fonts = [
        "arial.ttf",
        "times.ttf",
        "cour.ttf",
        "verdana.ttf",
        "georgia.ttf"
    ]

    # Randomly select a font for each letter
    selected_fonts = [random.choice(fonts) for _ in text]

    # Calculate the total width of the text
    text_width = sum([ImageFont.truetype(font, text_size).getlength(char) for char, font in zip(text, selected_fonts)])

    # Calculate the height of the text (using the first font as a reference)
    font = ImageFont.truetype(selected_fonts[0], text_size)
    bbox = font.getbbox(text)  # Get bounding box of the text
    font_height = bbox[3] - bbox[1]  # Calculate height from the bounding box

    # Calculate the position for the text (centered horizontally and vertically within the bottom border)
    image_width, image_height = bordered_image.size

    # Horizontal centering
    x = (image_width - text_width) / 2  # Center horizontally

    # Vertical positioning: Place text in the center of the bottom border
    # The bottom border starts at (image_height - border_width)
    # We want the text to be vertically centered within this border area
    y = image_height - border_width + (border_width - font_height) / 2

    # Determine text color
    if isinstance(text_color, str):
        if text_color == 'black':
            text_color = (0, 0, 0)
        elif text_color == 'white':
            text_color = (255, 255, 255)
        # Add more color mappings if needed
    elif isinstance(text_color, tuple):
        pass  # Use the provided RGB tuple
    else:
        raise ValueError("text_color must be a string (e.g., 'white', 'black') or an RGB tuple (e.g., (255, 0, 0))")

    # Draw each letter with a different font
    for i, (char, font_name) in enumerate(zip(text, selected_fonts)):
        font = ImageFont.truetype(font_name, text_size)
        if bold:
            font = ImageFont.truetype(font_name, text_size, encoding="unic", layout_engine=ImageFont.LAYOUT_RAQM)
        draw.text((x, y), char, font=font, fill=text_color)
        x += font.getlength(char)

    # Save the image
    output_path = os.path.join(output_dir, f"phase_{phase}.jpg")
    bordered_image.save(output_path)
    print(f"Image saved as {output_path}")
    return output_path


# Example usage:

image_path = 'img.png'
output_dir = create_output_directory(image_path)

phase_1 = create_mirrored_image(image_path, 2, output_dir, 1)
phase_2 = slice_and_shuffle_columns(phase_1, 20, output_dir, 2)
phase_3 = rotate_image_left(phase_2, output_dir, 3)
phase_4 = slice_and_shuffle_columns(phase_3, 60, output_dir, 4)
phase_5 = rotate_image_right(phase_4, output_dir, 5)
phase_6 = combine_images([image_path, phase_1, phase_2, phase_5], output_dir, 6)

# Adding Phase 7 with user-defined number of colors, palette size, and position
num_colors = 10  # You can change this value as needed
palette_size = 400  # You can change this value as needed
position = 'bottom'  # Options: 'top', 'bottom', 'left', 'right'
phase_7 = add_palette_to_image(phase_6, output_dir, 7, num_colors, palette_size, position)

# Adding Phase 8 with user-defined border color and width
border_color = 'white' # Options: 'black', 'white', or (R, G, B, A) tuple
border_width = 80  # You can change this value as needed
text = 'Christopher Alberts'
text_size = 40
bold = False
text_color = 'black'
phase_8 = add_border(phase_7, output_dir, 8, border_color, border_width, text, text_size, bold, text_color)

#
# if __name__ == "__main__":
#     processor = ImageProcessor("img.png")
#     processor.create_mirrored_image(image_path, 2, output_dir, 1).slice_and_shuffle_columns(phase_1, 20, output_dir, 2).rotate_image_left(phase_2, output_dir, 3).slice_and_shuffle_columns(phase_3, 60, output_dir, 4).rotate_image_right(phase_4, output_dir, 5).combine_images([image_path, phase_1, phase_2, phase_5], output_dir, 6).add_palette_to_image(phase_6, output_dir, 7, num_colors, palette_size, position).add_border(phase_7, output_dir, 8, border_color, border_width, text, text_size, bold, text_color)
