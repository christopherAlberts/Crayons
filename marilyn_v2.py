import os, random, datetime
from PIL import Image, ImageOps, ImageDraw, ImageFont

# If needed for the palette extraction:
import numpy as np
from sklearn.cluster import KMeans



class ImageProcessor:
    def __init__(self, image_path):
        self.original_image = image_path
        # Create an output directory based on the original image
        self.output_dir = self.create_output_directory(image_path)
        # current_image will always be the last processed image file path
        self.current_image = image_path
        # phases dictionary to store intermediate phase outputs by phase number
        self.phases = {}

    @staticmethod
    def create_output_directory(image_path):
        base_name = os.path.splitext(os.path.basename(image_path))[0]
        timestamp = datetime.datetime.now().strftime('%Y-%m-%d_%H-%M-%S')
        directory_name = f"{base_name}_{timestamp}"
        os.makedirs(directory_name, exist_ok=True)
        return directory_name

    def create_mirrored_image(self, image_path, num_flips, output_dir, phase):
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
        self.current_image = output_path
        self.phases[phase] = output_path
        return self

    def slice_and_shuffle_columns(self, image_path, num_columns, output_dir, phase):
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
        self.current_image = output_path
        self.phases[phase] = output_path
        return self

    def rotate_image_left(self, image_path, output_dir, phase):
        original = Image.open(image_path)
        rotated_image = original.rotate(90, expand=True)
        output_path = os.path.join(output_dir, f"phase_{phase}.jpg")
        rotated_image.save(output_path)
        print(f"Image saved as {output_path}")
        self.current_image = output_path
        self.phases[phase] = output_path
        return self

    def rotate_image_right(self, image_path, output_dir, phase):
        original = Image.open(image_path)
        rotated_image = original.rotate(-90, expand=True)
        output_path = os.path.join(output_dir, f"phase_{phase}.jpg")
        rotated_image.save(output_path)
        print(f"Image saved as {output_path}")
        self.current_image = output_path
        self.phases[phase] = output_path
        return self

    def combine_images(self, images, output_dir, phase):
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
        self.current_image = output_path
        self.phases[phase] = output_path
        return self

    @staticmethod
    def extract_color_palette(image_path, num_colors):
        image = Image.open(image_path).convert('RGB')
        image_data = np.array(image).reshape(-1, 3)
        kmeans = KMeans(n_clusters=num_colors)
        kmeans.fit(image_data)
        colors = kmeans.cluster_centers_.astype(int)
        colors = sorted(colors, key=lambda rgb: sum(rgb))
        return [tuple(color) for color in colors]

    @staticmethod
    def create_palette_image(palette, width, height, orientation='horizontal'):
        if orientation == 'horizontal':
            palette_image = Image.new('RGB', (width, height))
            block_width = width // len(palette)
            remainder = width - block_width * len(palette)
            # Shift the blocks to the right by the remainder so the extra pixels are on the left.
            for i, color in enumerate(palette):
                block = Image.new('RGB', (block_width, height), color)
                palette_image.paste(block, (remainder + i * block_width, 0))
            return palette_image
        else:
            palette_image = Image.new('RGB', (width, height))
            block_height = height // len(palette)
            remainder = height - block_height * len(palette)
            # Shift the blocks down by the remainder so the extra pixels are at the top.
            for i, color in enumerate(palette):
                block = Image.new('RGB', (width, block_height), color)
                palette_image.paste(block, (0, remainder + i * block_height))
            return palette_image

    def add_palette_to_image(self, image_path, output_dir, phase, num_colors, palette_size, position):
        original = Image.open(image_path)
        palette = self.extract_color_palette(image_path, num_colors)

        if position in ['top', 'bottom']:
            palette_image = self.create_palette_image(palette, original.width, palette_size, 'horizontal')
            combined_height = original.height + palette_image.height
            combined_image = Image.new('RGB', (original.width, combined_height))
            if position == 'top':
                combined_image.paste(palette_image, (0, 0))
                combined_image.paste(original, (0, palette_image.height))
            else:
                combined_image.paste(original, (0, 0))
                combined_image.paste(palette_image, (0, original.height))
        elif position in ['left', 'right']:
            palette_image = self.create_palette_image(palette, palette_size, original.height, 'vertical')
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
        self.current_image = output_path
        self.phases[phase] = output_path
        return self

    def add_border(self, image_path, output_dir, phase, border_color, border_width, text="", text_size=30, bold=False, text_color='black'):
        image = Image.open(image_path)
        if border_color == 'black':
            color = (0, 0, 0)
        elif border_color == 'white':
            color = (255, 255, 255)
        else:
            color = border_color

        bordered_image = ImageOps.expand(image, border=border_width, fill=color)
        draw = ImageDraw.Draw(bordered_image)

        fonts = [
            "arial.ttf",
            "times.ttf",
            "cour.ttf",
            "verdana.ttf",
            "georgia.ttf"
        ]
        selected_fonts = [random.choice(fonts) for _ in text]

        text_width = sum([ImageFont.truetype(font, text_size).getlength(char) for char, font in zip(text, selected_fonts)])
        font = ImageFont.truetype(selected_fonts[0], text_size)
        bbox = font.getbbox(text)
        font_height = bbox[3] - bbox[1]

        image_width, image_height = bordered_image.size
        x = (image_width - text_width) / 2
        y = image_height - border_width + (border_width - font_height) / 2

        if isinstance(text_color, str):
            if text_color == 'black':
                text_color = (0, 0, 0)
            elif text_color == 'white':
                text_color = (255, 255, 255)
        elif isinstance(text_color, tuple):
            pass
        else:
            raise ValueError("text_color must be a string or an RGB tuple")

        for char, font_name in zip(text, selected_fonts):
            font = ImageFont.truetype(font_name, text_size)
            if bold:
                font = ImageFont.truetype(font_name, text_size, encoding="unic", layout_engine=ImageFont.LAYOUT_RAQM)
            draw.text((x, y), char, font=font, fill=text_color)
            x += font.getlength(char)

        output_path = os.path.join(output_dir, f"phase_{phase}.jpg")
        bordered_image.save(output_path)
        print(f"Image saved as {output_path}")
        self.current_image = output_path
        self.phases[phase] = output_path
        return self

    def combine_left_right(self, left_image_path, right_image_path, output_dir, phase):
        """
        Combines two images by taking the left half of the first image and the right half of the second image.
        Both images are resized to a common height (using the smaller of the two heights) before combining.
        """
        left_img = Image.open(left_image_path)
        right_img = Image.open(right_image_path)

        # Determine common height (using the smaller height)
        common_height = min(left_img.height, right_img.height)
        left_img = left_img.resize((int(left_img.width * common_height / left_img.height), common_height))
        right_img = right_img.resize((int(right_img.width * common_height / right_img.height), common_height))

        # Crop left half from the first image and right half from the second image
        left_half = left_img.crop((0, 0, left_img.width // 2, common_height))
        right_half = right_img.crop((right_img.width // 2, 0, right_img.width, common_height))

        combined_width = left_half.width + right_half.width
        combined_image = Image.new('RGB', (combined_width, common_height))
        combined_image.paste(left_half, (0, 0))
        combined_image.paste(right_half, (left_half.width, 0))

        output_path = os.path.join(output_dir, f"phase_{phase}.jpg")
        combined_image.save(output_path)
        print(f"Image saved as {output_path}")
        self.current_image = output_path
        self.phases[phase] = output_path
        return self

    def combine_top_bottom(self, top_image_path, bottom_image_path, output_dir, phase):
        """
        Combines two images by taking the top half of the first image and the bottom half of the second image.
        Both images are resized to a common width (using the smaller of the two widths) before combining.
        """
        top_img = Image.open(top_image_path)
        bottom_img = Image.open(bottom_image_path)

        # Determine common width (using the smaller width)
        common_width = min(top_img.width, bottom_img.width)
        new_top_height = int(top_img.height * (common_width / top_img.width))
        new_bottom_height = int(bottom_img.height * (common_width / bottom_img.width))
        top_img = top_img.resize((common_width, new_top_height))
        bottom_img = bottom_img.resize((common_width, new_bottom_height))

        # Crop the top half of the first image and the bottom half of the second image
        top_half = top_img.crop((0, 0, common_width, top_img.height // 2))
        bottom_half = bottom_img.crop((0, bottom_img.height // 2, common_width, bottom_img.height))

        combined_height = top_half.height + bottom_half.height
        combined_image = Image.new('RGB', (common_width, combined_height))
        combined_image.paste(top_half, (0, 0))
        combined_image.paste(bottom_half, (0, top_half.height))

        output_path = os.path.join(output_dir, f"phase_{phase}.jpg")
        combined_image.save(output_path)
        print(f"Image saved as {output_path}")
        self.current_image = output_path
        self.phases[phase] = output_path
        return self

    def add_code_annotation(self, image_path, output_dir, phase, position,
                            code_color_mode="plain", font_size=20, font_path="Courier New",
                            min_line_height=20, code_layout="single_column"):
        """
        Adds source code as an annotation to an image, ensuring the image spans full width (top/bottom)
        or height (left/right) of the combined image.

        Parameters:
        - image_path (str): Path to the main image.
        - output_dir (str): Directory to save the output image.
        - phase (int or str): Phase identifier for the output file name.
        - position (str): 'left', 'right', 'top', or 'bottom'.
        - code_color_mode (str): 'plain' for black text, 'multicolor' for syntax highlighting.
        - font_size (int): Font size for the code.
        - font_path (str): Path to a monospaced font.
        - min_line_height (int): Minimum line height for 'multi_column' layout.
        - code_layout (str): 'multi_column' or 'single_column'.

        Returns:
        - self: For method chaining.
        """
        # Load the code
        try:
            code_file = __file__
        except NameError:
            import inspect
            code_file = inspect.getfile(inspect.currentframe())
        with open(code_file, "r") as f:
            code_str = f.read()
        lines = code_str.splitlines()
        num_lines = len(lines)

        # Load the main image
        main_img = Image.open(image_path).convert("RGB")

        # Handle Pygments for multicolor mode
        if code_color_mode == "multicolor":
            try:
                from pygments import highlight
                from pygments.lexers import PythonLexer
                from pygments.formatters import ImageFormatter
                from io import BytesIO
            except ImportError:
                print("Pygments not available; using plain mode.")
                code_color_mode = "plain"

        # Determine columns
        if code_layout == "multi_column":
            max_lines_per_column = max(1, main_img.height // min_line_height)
            num_columns = (num_lines + max_lines_per_column - 1) // max_lines_per_column
        elif code_layout == "single_column":
            num_columns = 1
        else:
            raise ValueError("code_layout must be 'single_column' or 'multi_column'")

        # Render code chunks
        chunk_images = []
        for i in range(num_columns):
            if code_layout == "multi_column":
                start_idx = i * max_lines_per_column
                end_idx = min(start_idx + max_lines_per_column, num_lines)
            else:
                start_idx = 0
                end_idx = num_lines
            chunk_lines = lines[start_idx:end_idx]
            chunk_str = "\n".join(chunk_lines)

            if code_color_mode == "multicolor":
                formatter = ImageFormatter(font_name=font_path, font_size=font_size, line_numbers=False)
                code_bytes = highlight(chunk_str, PythonLexer(), formatter)
                chunk_img = Image.open(BytesIO(code_bytes)).convert("RGB")
            else:
                try:
                    font = ImageFont.truetype(font_path, font_size)
                except:
                    print(f"Font {font_path} failed; using default.")
                    font = ImageFont.load_default()
                max_width = 0
                line_height = 0
                for line in chunk_lines:
                    bbox = font.getbbox(line)
                    max_width = max(max_width, bbox[2] - bbox[0])
                    line_height = max(line_height, bbox[3] - bbox[1])
                chunk_height = line_height * len(chunk_lines)
                chunk_img = Image.new("RGB", (max_width, chunk_height), "white")
                draw = ImageDraw.Draw(chunk_img)
                y = 0
                for line in chunk_lines:
                    draw.text((0, y), line, fill="black", font=font)
                    y += line_height
            chunk_images.append(chunk_img)

        # Combine chunks
        if num_columns > 1:
            max_chunk_width = max(img.width for img in chunk_images)
            max_chunk_height = max(img.height for img in chunk_images)
            code_image = Image.new("RGB", (max_chunk_width * num_columns, max_chunk_height), "white")
            for i, chunk_img in enumerate(chunk_images):
                code_image.paste(chunk_img, (i * max_chunk_width, 0))
        else:
            code_image = chunk_images[0]

        # Combine with main image
        if position in ["left", "right"]:
            # Resize code to match main image height
            common_height = main_img.height
            code_ratio = common_height / code_image.height
            new_code_width = int(code_image.width * code_ratio)
            code_img_resized = code_image.resize((new_code_width, common_height), Image.LANCZOS)
            combined_width = main_img.width + new_code_width
            combined_image = Image.new("RGB", (combined_width, common_height))
            if position == "left":
                combined_image.paste(code_img_resized, (0, 0))
                combined_image.paste(main_img, (new_code_width, 0))
            else:
                combined_image.paste(main_img, (0, 0))
                combined_image.paste(code_img_resized, (main_img.width, 0))
        elif position in ["top", "bottom"]:
            # Resize code to match main image width
            common_width = main_img.width
            code_ratio = common_width / code_image.width
            new_code_height = int(code_image.height * code_ratio)
            code_img_resized = code_image.resize((common_width, new_code_height), Image.LANCZOS)
            combined_height = main_img.height + new_code_height
            combined_image = Image.new("RGB", (common_width, combined_height))
            if position == "top":
                combined_image.paste(code_img_resized, (0, 0))
                combined_image.paste(main_img, (0, new_code_height))
            else:
                combined_image.paste(main_img, (0, 0))
                combined_image.paste(code_img_resized, (0, main_img.height))
        else:
            raise ValueError("Position must be 'left', 'right', 'top', or 'bottom'")

        # Save output
        output_path = os.path.join(output_dir, f"phase_{phase}.jpg")
        combined_image.save(output_path)
        print(f"Image saved as {output_path}")
        self.current_image = output_path
        self.phases[phase] = output_path
        return self

    @staticmethod
    def ascii_to_xyz(index):
        """
        Map an ASCII index (0-127) to a triplet (x, y, z).

        Args:
            index (int): ASCII value between 0 and 127.

        Returns:
            tuple: (x, y, z) where x, y are 0-4 and z is 0-5.

        Raises:
            ValueError: If index is out of range.
        """
        if not 0 <= index <= 127:
            raise ValueError("Index must be between 0 and 127")
        x = index // 30
        y = (index % 30) // 6
        z = index % 6
        return x, y, z

    def encode_image(self, text, phase):
        """
        Encode text into the current image and save as a new phase.

        Args:
            text (str): Text to encode.
            phase (int): Phase number for the encoded image output.

        Returns:
            self: Allows method chaining.

        Raises:
            ValueError: If the image lacks enough pixels for the text plus terminator.
        """
        img = Image.open(self.current_image).convert('RGB')
        pixels = img.load()
        width, height = img.size
        num_pixels = width * height

        if num_pixels < len(text) + 1:
            raise ValueError("Image does not have enough pixels to encode the text")

        text_to_encode = text + '\0'  # Null terminator

        for i, char in enumerate(text_to_encode):
            index = ord(char)
            x, y, z = self.ascii_to_xyz(index)  # Call static method with self

            px = i % width
            py = i // width
            r, g, b = pixels[px, py]

            r_new = r + x if r + x <= 255 else r - x
            g_new = g + y if g + y <= 255 else g - y
            b_new = b + z if b + z <= 255 else b - z

            pixels[px, py] = (r_new, g_new, b_new)

        output_path = os.path.join(self.output_dir, f"phase_{phase}.png")
        img.save(output_path)
        print(f"Image saved as {output_path}")
        self.current_image = output_path
        self.phases[phase] = output_path
        return self

    def decode_image(self, path_to_original_image, path_to_encrypted_image):
        """
        Decode text from an encoded image using an original image from a prior phase.

        Args:
            path_to_original_image
            path_to_encrypted_image

        Returns:
            str: The decoded text.

        Raises:
            ValueError: If images differ in size or invalid modifications are detected.
        """
        original_path = path_to_original_image
        encoded_path  = path_to_encrypted_image

        original_img = Image.open(original_path).convert('RGB')
        encoded_img  = Image.open(encoded_path).convert('RGB')
        if original_img.size != encoded_img.size:
            raise ValueError("Images must be the same size")

        original_pixels = original_img.load()
        encoded_pixels = encoded_img.load()
        width, height = original_img.size

        text = ''

        for i in range(width * height):
            px = i % width
            py = i // width

            r_orig, g_orig, b_orig = original_pixels[px, py]
            r_enc, g_enc, b_enc = encoded_pixels[px, py]

            diff_r = r_enc - r_orig
            diff_g = g_enc - g_orig
            diff_b = b_enc - b_orig

            # Determine modifications (x, y, z)
            x = diff_r if diff_r >= 0 else -diff_r
            y = diff_g if diff_g >= 0 else -diff_g
            z = diff_b if diff_b >= 0 else -diff_b

            if x > 4 or y > 4 or z > 5:
                raise ValueError("Invalid modification values detected")

            index = x * 30 + y * 6 + z

            if index == 0:  # Null terminator
                break
            elif 1 <= index <= 127:
                text += chr(index)
            else:
                raise ValueError("Decoded index out of valid ASCII range")

        return text

# Example usage replicating your original processing sequence and testing the new function:
if __name__ == "__main__":
    # Parameters for the later phases
    original_image = "img.png"
    encrypted_image = "phase_1.png"
    num_colors = 10
    palette_size = 400
    position = 'bottom'
    border_color = 'white'
    border_width = 50
    text = 'Christopher Alberts'
    text_size = 40
    bold = False
    text_color = 'black'

    processor = ImageProcessor(original_image)

    processor.create_mirrored_image("img.png", 2, processor.output_dir, 1) \
             .slice_and_shuffle_columns(processor.phases[1], 20, processor.output_dir, 2) \
             .rotate_image_left(processor.phases[2], processor.output_dir, 3) \
             .slice_and_shuffle_columns(processor.phases[3], 60, processor.output_dir, 4) \
             .rotate_image_right(processor.phases[4], processor.output_dir, 5) \
             .combine_images(["img.png", processor.phases[1], processor.phases[2], processor.phases[5]], processor.output_dir, 6) \
             .add_palette_to_image(processor.phases[6], processor.output_dir, 7, num_colors, palette_size, position) \
             .add_border(processor.phases[7], processor.output_dir, 8, border_color, border_width, text, text_size, bold, text_color)

    # processor.create_mirrored_image(original_image, 2, processor.output_dir, 1) \
    #     .slice_and_shuffle_columns(processor.phases[1], 40, processor.output_dir, 2) \
    #     .rotate_image_left(processor.phases[2], processor.output_dir, 3) \
    #     .slice_and_shuffle_columns(processor.phases[3], 80, processor.output_dir, 4) \
    #     .rotate_image_right(processor.phases[4], processor.output_dir, 5) \
    #     .combine_left_right(original_image, processor.phases[5], processor.output_dir, 6) \
    #     .add_palette_to_image(processor.phases[6], processor.output_dir, 7, num_colors, palette_size, position) \
    #     .add_border(processor.phases[7], processor.output_dir, 8, border_color, border_width, text, text_size, bold,text_color)



    # processor.create_mirrored_image(original_image, 2, processor.output_dir, 1) \
    #     .slice_and_shuffle_columns(processor.phases[1], 40, processor.output_dir, 2) \
    #     .rotate_image_left(processor.phases[2], processor.output_dir, 3) \
    #     .slice_and_shuffle_columns(processor.phases[3], 80, processor.output_dir, 4) \
    #     .rotate_image_right(processor.phases[4], processor.output_dir, 5) \
    #     .combine_left_right(original_image, processor.phases[5], processor.output_dir, 6) \
    #     .add_palette_to_image(processor.phases[6], processor.output_dir, 7, num_colors, palette_size, position) \
    #     .add_code_annotation(processor.phases[7], processor.output_dir, 8, position="bottom", code_color_mode="multicolor", font_size=18) \
    #     .add_border(processor.phases[8], processor.output_dir, 9, border_color, border_width, text, text_size, bold,text_color)
    #

# Encode text into the mirrored image (phase 1 -> phase 2)
#     processor.encode_image("Hello, World!", 1)

    # Decode the text
    # decoded_text = processor.decode_image(original_image, encrypted_image)
    # print(f"Decoded text: {decoded_text}")  # Should print: Hello, World!
