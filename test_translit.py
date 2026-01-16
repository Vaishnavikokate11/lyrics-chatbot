from unidecode import unidecode

text = """
मेरी बेफिक्री की फिक्र तू
मेरी सांसों का है ज़िक्र तू
हम हमक़दम से हमराह हुए
अब हमराह से हमनवा हुए
"""

print("Original:")
print(text)

print("-" * 20)
print("Unidecode Output (Hinglish):")
print(unidecode(text))
