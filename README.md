# Word Translator

A simple Python application that translates words to simple meanings by fetching definitions from the internet.

## Features

- Translate single words or multiple words at once
- Fetches definitions from online dictionary API
- Simplifies complex definitions to basic meanings
- Caches results for faster repeated lookups
- User-friendly command-line interface

## Installation

1. Clone or download the project
2. Navigate to the project directory:

   ```bash
   cd word_translator
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

### Interactive Mode

Run the application and enter words interactively:

```bash
python src/main.py
```

You'll see a prompt where you can enter words separated by commas:

```
Enter word(s) (comma-separated): cat,dog,house
```

### Example Output

```
=== Word Translator ===
Enter words to translate (type 'quit' to exit)

Enter word(s) (comma-separated): cat,dog,house

==================================================
cat = A small domesticated carnivorous mammal with soft fur, a short snout, and retractile claws.
dog = A domesticated carnivorous mammal that typically has a long snout, an acute sense of smell, and a barking, howling, or whining voice.
house = A building for human habitation, especially one that is lived in by a family or small group of people.
==================================================
```

### Batch Translation

You can also use the WordTranslator class programmatically:

```python
from src.main import WordTranslator

translator = WordTranslator()
results = translator.translate_words(['cat', 'dog', 'house'])
for word, meaning in results.items():
    print(f"{word} = {meaning}")
```

## How It Works

The application uses the free Dictionary API (https://dictionaryapi.dev/) to fetch word definitions. It then processes the definitions to remove complex phrases and simplify the meaning to its core essence.

## Dependencies

- `requests` - For making HTTP requests to the dictionary API
- `pytest` - For running tests (optional)

## Project Structure

```
word_translator/
├── src/
│   └── main.py          # Main application file
├── tests/              # Test files (if any)
├── docs/               # Documentation (if any)
├── requirements.txt    # Python dependencies
└── README.md          # This file
```

## License

This project is open source and available under the MIT License.

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## Support

If you encounter any issues or have questions, please open an issue in the repository.
