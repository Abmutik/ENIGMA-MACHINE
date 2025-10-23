import random

def generate_wiring(alphabet):
    lst = list(alphabet)
    random.shuffle(lst)
    return ''.join(lst)

def generate_reflector(alphabet):
    size = len(alphabet)
    ref_lst = list(alphabet)
    random.shuffle(ref_lst)
    reflector = [''] * size
    for i in range(0, size // 2 * 2, 2):
        a = ref_lst[i]
        b = ref_lst[i + 1]
        reflector[alphabet.index(a)] = b
        reflector[alphabet.index(b)] = a
    if size % 2 == 1:
        fixed = ref_lst[-1]
        reflector[alphabet.index(fixed)] = fixed
    return ''.join(reflector)

def enigma_machine(language, message, initial_positions=[0, 0, 0], plugboard={}, seed=42):

    language = language.lower()
    if language == 'english':
        alphabet = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
        size = 26
        rotors = [
            "EKMFLGDQVZNTOWYHXUSPAIBRCJ",  # Rotor I
            "AJDKSIRUXBLHWTMCQGZNPYFVOE",  # Rotor II
            "BDFHJLCPRTXVZNYEIWGAKMUSQO"   # Rotor III
        ]
        reflector = "YRUHQSLDPXNGOKMIEBFZCWVJAT"  # Reflector B
    elif language == 'russian':
        alphabet = "АБВГДЕЁЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯ"
        size = 33
        random.seed(seed)  # For reproducible random wirings
        rotors = [generate_wiring(alphabet) for _ in range(3)]
        reflector = generate_reflector(alphabet)
    else:
        raise ValueError("Unsupported language. Use 'english' or 'russian'.")


    plug = {}
    for k, v in plugboard.items():
        plug[k.upper()] = v.upper()
        plug[v.upper()] = k.upper()


    positions = list(initial_positions)

    output = ""
    message = message.upper()
    for char in message:
        if char not in alphabet:
            output += char
            continue


        positions[0] = (positions[0] + 1) % size
        if positions[0] == 0:
            positions[1] = (positions[1] + 1) % size
        if positions[1] == 0:
            positions[2] = (positions[2] + 1) % size


        c = plug.get(char, char)


        idx = alphabet.index(c)
        for i in range(3):
            idx = (idx + positions[i]) % size
            idx = alphabet.index(rotors[i][idx])
            idx = (idx - positions[i]) % size


        idx = alphabet.index(reflector[idx])


        for i in range(2, -1, -1):
            idx = (idx + positions[i]) % size
            idx = rotors[i].index(alphabet[idx])
            idx = (idx - positions[i]) % size

        # Plugboard out
        c = alphabet[idx]
        c = plug.get(c, c)

        output += c

    return output


if __name__ == "__main__":
    print("Enigma Machine Simulator")
    language = input("Enter language (english/russian): ").lower()
    message = input("Enter message: ")
    action = input("Enter action (encrypt/decrypt): ").lower()

    positions = [0, 0, 0]

    plugboard = {}

    result = enigma_machine(language, message, positions, plugboard)
    print(f"Result: {result}")