from deep_translator import GoogleTranslator

def translate_text(text, target_lang):
    translated = GoogleTranslator(source='auto', target=target_lang).translate(text)
    return translated

def translate_timestamps(timestamp_list, target):

    translated_list = []

    for line in timestamp_list:

        # Split time and text
        parts = line.split(" : ")

        time_part = parts[0]     # 0.00s - 3.50s
        text_part = parts[1]     # Hello everyone

        # Translate only text
        translated_text = translate_text(text_part, target)

        # Combine back
        new_line = f"{time_part} : {translated_text}"

        translated_list.append(new_line)

    return translated_list