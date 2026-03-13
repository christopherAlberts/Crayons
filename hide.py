from PIL import Image
import sys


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


def encode_image(original_image_path, text, encoded_image_path):
    """
    Encode text into an image by modifying pixel RGB values.

    Args:
        original_image_path (str): Path to the original image.
        text (str): Text to encode.
        encoded_image_path (str): Path to save the encoded image.

    Raises:
        ValueError: If the image lacks enough pixels for the text plus terminator.
    """
    # Open and convert image to RGB
    img = Image.open(original_image_path).convert('RGB')
    pixels = img.load()
    width, height = img.size
    num_pixels = width * height

    # Check if image has enough pixels (text length + null terminator)
    if num_pixels < len(text) + 1:
        raise ValueError("Image does not have enough pixels to encode the text")

    # Append null terminator to text
    text_to_encode = text + '\0'

    # Encode each character into a pixel
    for i, char in enumerate(text_to_encode):
        index = ord(char)
        x, y, z = ascii_to_xyz(index)

        # Calculate pixel position in row-major order
        px = i % width
        py = i // width
        r, g, b = pixels[px, py]

        # Modify RGB values: add if possible, else subtract
        r_new = r + x if r + x <= 255 else r - x
        g_new = g + y if g + y <= 255 else g - y
        b_new = b + z if b + z <= 255 else b - z

        pixels[px, py] = (r_new, g_new, b_new)

    # Save the encoded image
    img.save(encoded_image_path)


def decode_image(original_image_path, encoded_image_path):
    """
    Decode text from an encoded image using the original image.

    Args:
        original_image_path (str): Path to the original image.
        encoded_image_path (str): Path to the encoded image.

    Returns:
        str: The decoded text.

    Raises:
        ValueError: If images differ in size or invalid modifications are detected.
    """
    # Open both images and ensure they match
    original_img = Image.open(original_image_path).convert('RGB')
    encoded_img = Image.open(encoded_image_path).convert('RGB')
    if original_img.size != encoded_img.size:
        raise ValueError("Images must be the same size")

    original_pixels = original_img.load()
    encoded_pixels = encoded_img.load()
    width, height = original_img.size

    text = ''

    # Decode pixels until null terminator
    for i in range(width * height):
        px = i % width
        py = i // width

        # Get original and encoded RGB values
        r_orig, g_orig, b_orig = original_pixels[px, py]
        r_enc, g_enc, b_enc = encoded_pixels[px, py]

        # Calculate differences
        diff_r = r_enc - r_orig
        diff_g = g_enc - g_orig
        diff_b = b_enc - b_orig

        # Determine modifications (x, y, z)
        x = diff_r if diff_r >= 0 else -diff_r
        y = diff_g if diff_g >= 0 else -diff_g
        z = diff_b if diff_b >= 0 else -diff_b

        # Validate modification ranges
        if x > 4 or y > 4 or z > 5:
            raise ValueError("Invalid modification values detected")

        # Map back to ASCII index
        index = x * 30 + y * 6 + z

        if index == 0:
            break  # Stop at null terminator
        elif 1 <= index <= 127:
            text += chr(index)
        else:
            raise ValueError("Decoded index out of valid ASCII range")

    return text


def main():
    """
    Handle command-line arguments to encode or decode text in an image.
    """
    if len(sys.argv) < 4:
        print("Usage:")
        print("  To encode: python script.py encode original_image.jpg \"text\" encoded_image.jpg")
        print("  To decode: python script.py decode original_image.jpg encoded_image.jpg")
        return

    command = sys.argv[1]

    if command == "encode":
        if len(sys.argv) != 5:
            print("Encode usage: python script.py encode original_image.jpg \"text\" encoded_image.jpg")
            return
        original_image_path = sys.argv[2]
        text = sys.argv[3]
        encoded_image_path = sys.argv[4]
        encode_image(original_image_path, text, encoded_image_path)
        print(f"Text encoded into {encoded_image_path}")

    elif command == "decode":
        if len(sys.argv) != 4:
            print("Decode usage: python script.py decode original_image.jpg encoded_image.jpg")
            return
        original_image_path = sys.argv[2]
        encoded_image_path = sys.argv[3]
        text = decode_image(original_image_path, encoded_image_path)
        print(f"Decoded text: {text}")

    else:
        print("Invalid command. Use 'encode' or 'decode'.")


if __name__ == "__main__":
    # main()

    original_image_path = "img.png"
    encoded_image_path = "img_encoded.png"

    text = """Marilyn Monroe was an American actress, comedienne, singer, and model. Monroe is of English, Irish, Scottish and Welsh descent. She became one of the world's most enduring iconic figures and is remembered both for her winsome embodiment of the Hollywood sex symbol and her tragic personal and professional struggles within the film industry. Her life and death are still the subjects of much controversy and speculation.

She was born Norma Jeane Mortenson at the Los Angeles County Hospital on June 1, 1926. Her mother, Gladys Pearl (Monroe), was born in Piedras Negras, Coahuila, Mexico, to American parents from Indiana and Missouri, and was a film-cutter at Consolidated Film Industries. Marilyn's biological father has been established through DNA testing as Charles Stanley Gifford, who had been born in Newport, Rhode Island, to a family with deep roots in the state. Because Gladys was mentally and financially unable to care for young Marilyn, Gladys placed her in the care of a foster family, The Bolenders. Although the Bolender family wanted to adopt Marilyn, Gladys was eventually able to stabilize her lifestyle and took Marilyn back in her care when Marilyn was 7 years old. However, shortly after regaining custody of Marilyn, Gladys had a complete mental breakdown and was diagnosed as a paranoid schizophrenic and was committed to a state mental hospital. Gladys spent the rest of her life going in and out of hospitals and rarely had contact with young Marilyn. Once Marilyn became an adult and celebrated as a film star, she paid a woman by the name of Inez Melson to look in on the institutionalized Gladys and give detailed reports of her progress. Gladys outlived her daughter, dying in 1984.

Marilyn was then taken in by Gladys' best friend Grace Goddard, who, after a series of foster homes, placed Marilyn into the Los Angeles Orphan's Home in 1935. Marilyn was traumatized by her experience there despite the Orphan's Home being an adequate living facility. Grace Goddard eventually took Marilyn back to live with her in 1937 although this stay did not last long as Grace's husband began molesting Marilyn. Marilyn went to live with Grace's Aunt Ana after this incident, although due to Aunt Ana's advanced age she could not care properly for Marilyn. Marilyn once again for the third time had to return to live with the Goddards. The Goddards planned to relocated and according to law, could not take Marilyn with them. She only had two choices: return to the orphanage or get married. Marilyn was only 16 years old.

She decided to marry a neighborhood friend named James Dougherty; he went into the military, she modeled, they divorced in 1946. She owned 400 books (including Tolstoy, Whitman, Milton), listened to Beethoven records, studied acting at the Actors' lab in Hollywood, and took literature courses at UCLA downtown. 20th Century Fox gave her a contract but let it lapse a year later. In 1948, Columbia gave her a six-month contract, turned her over to coach Natasha Lytess and featured her in the B movie Ladies of the Chorus (1948) in which she sang three numbers : "Every Baby Needs a Da Da Daddy", "Anyone Can Tell I Love You" and "The Ladies of the Chorus" with Adele Jergens (dubbed by Virginia Rees) and others. Joseph L. Mankiewicz saw her in a small part in The Asphalt Jungle (1950) and put her in All About Eve (1950) , resulting in 20th Century re-signing her to a seven-year contract. Niagara (1953) and Gentlemen Prefer Blondes (1953) launched her as a sex symbol superstar.

When she went to a supper honoring her in the The Seven Year Itch (1955) , she arrived in a red chiffon gown borrowed from the studio (she had never owned a gown). That same year, she married and divorced baseball great Joe DiMaggio (their wedding night was spent in Paso Robles, California). After The Seven Year Itch (1955) , she wanted serious acting to replace the sexpot image and went to New York's Actors Studio. She worked with director Lee Strasberg and also underwent psychoanalysis to learn more about herself. Critics praised her transformation in Bus Stop (1956) and the press was stunned by her marriage to playwright Arthur Miller . True to form, she had no veil to match her beige wedding dress so she dyed one in coffee; he wore one of the two suits he owned. They went to England that fall where she made The Prince and the Showgirl (1957) with Laurence Olivier , fighting with him and falling further prey to alcohol and pills. Two miscarriages and gynecological surgery followed. So had an affair with Yves Montand . Work on her last picture The Misfits (1961) , written for her by departing husband Miller, was interrupted by exhaustion. She was dropped from the unfinished Something's Got to Give (1962) due to chronic lateness and drug dependency.

On August 4, 1962, Marilyn Monroe's day began with threatening phone calls. Dr. Ralph Greenson, Marilyn's physician, came over the following day and quoted later in a document "Felt it was possible that Marilyn had felt rejected by some of the people she had been close to." Apart from being upset that her publicist slept too long, she seemed fine. Pat Newcombe, who had stayed the previous night at Marilyn's house, left in the early evening as did Greenson who had a dinner date. Marilyn was upset he couldn't stay, and around 7:30pm she telephoned him to say that her second husband's son had called her. Peter Lawford also called Marilyn, inviting her to dinner, but she declined. Lawford later said her speech was slurred. As the evening went on there were other phone calls, including one from Jose Belanos, who said he thought she sounded fine. According to the funeral directors, Marilyn died sometime between 9:30pm and 11:30pm. Her maid unable to raise her but seeing a light under her locked door, called the police shortly after midnight. She also phoned Ralph Greenson who, on arrival, could not break down the bedroom door. He eventually broke in through French windows and found Marilyn dead in bed. The coroner stated she had died from acute barbiturate poisoning, and it was a 'probable suicide' though many conspiracies would follow in the years after her death.
- IMDb Mini Biography By: Ed Stephan <stephan@cc.wwu.edu>
Probably the most celebrated of all actresses, Marilyn Monroe was born Norma Jeane Mortenson on June 1, 1926, in the charity ward of the Los Angeles General Hospital. Her mother, Gladys Pearl (Monroe), was born in Piedras Negras, Coahuila, Mexico, to American parents from Indiana and Missouri, and was a film-cutter at Consolidated Film Industries. Marilyn's biological father has been established through DNA testing as Charles Stanley Gifford, who had been born in Newport, Rhode Island, to a family with deep roots in the state. Marilyn grew up not knowing for sure who her father really was. Gladys gave Norma Jeane the name of Baker. Poverty was a constant companion to Gladys and Norma. Gladys, who was extremely attractive and later worked for R.K.O. Studios, suffered from mental illness and was in and out of mental institutions for the rest of her life, and because of that Norma Jeane spent time in foster homes. When she was nine, she was placed in an orphanage where she was to stay for the next two years. Upon being released from the orphanage, she went to yet another foster home. In 1942, at sixteen years old, Norma Jeane married twenty-one-year-old aircraft plant worker James Dougherty. The marriage lasted only four years, and they divorced in 1946. By this time, Marilyn began to model swimsuits and bleached her hair blonde. Various shots made their way into the public eye, where some were eventually seen by R.K.O. Pictures head Howard Hughes. He offered Marilyn a screen test, but an agent suggested that 20th Century-Fox would be the better choice for her, since it was a much bigger and more prestigious studio. She was signed to a contract at $125 per week for a six-month period and that was increased by $25 per week at the end of that time when her contract was lengthened.

Her first film was in 1947 with a bit part in The Shocking Miss Pilgrim (1947). Her next production was not much better, a bit in the forgettable Summer Lightning (1948). Two of the three brief scenes in which she appeared wound up on the cutting room floor. Later that same year, she was given a somewhat better role as Evie in Dangerous Years (1947). However, Fox declined to renew her contract, so she went back to modeling and acting school."""

    encode_image(original_image_path, text, encoded_image_path)
    text = decode_image(original_image_path, encoded_image_path)
    print(f"Decoded text: {text}")

    # text = decode_image("img.png", "phase_1.png")
    # print(f"Decoded text: {text}")