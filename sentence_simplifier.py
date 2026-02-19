#!/usr/bin/env python3
"""
Sentence Simplifier for B1 Level (Penguin Readers Level 3-4)
Simplifies complex sentences to intermediate English level.
"""

import sys
import re
from typing import List, Dict, Tuple

try:
    import textstat
    from nltk.tokenize import sent_tokenize, word_tokenize
except ImportError:
    print("Error: Required libraries not installed.")
    print("Please run: pip install textstat nltk")
    sys.exit(1)


class SentenceSimplifier:
    """
    Simplifies sentences to B1 level (Penguin Readers Level 3-4).
    
    B1 Level Targets:
    - Flesch-Kincaid Grade Level: 6.0 - 8.0
    - Flesch Reading Ease: 60 - 80
    - Sentence Length: 12 - 18 words
    - Vocabulary: Common words, no academic terms
    """

    def __init__(self):
        # B1 Level thresholds (Penguin Readers Level 3-4)
        self.max_flesch_kincaid = 8.0
        self.min_flesch_reading_ease = 60.0
        self.max_sentence_length = 18
        self.min_sentence_length = 8

        # Word replacements for simplification
        self.word_replacements = {
            "utilize": "use",
            "implement": "do",
            "facilitate": "help",
            "subsequently": "then",
            "consequently": "so",
            "therefore": "so",
            "however": "but",
            "moreover": "also",
            "furthermore": "also",
            "nevertheless": "but",
            "nonetheless": "but",
            "commence": "start",
            "initiate": "start",
            "terminate": "end",
            "acquire": "get",
            "obtain": "get",
            "purchase": "buy",
            "consume": "eat",
            "ingest": "eat",
            "perceive": "see",
            "comprehend": "understand",
            "elucidate": "explain",
            "demonstrate": "show",
            "indicate": "show",
            "significant": "important",
            "substantial": "big",
            "considerable": "much",
            "numerous": "many",
            "various": "different",
            "diverse": "different",
            "frequently": "often",
            "occasionally": "sometimes",
            "immediately": "right away",
            "instantly": "right away",
            "construction": "building",
            "negotiation": "talk",
            "intervention": "help",
            "preservation": "keeping",
            "permanence": "staying",
            "authority": "power",
            "structure": "building",
            "monument": "memorial",
            "ecosystem": "system",
            "stability": "balance",
            "predictions": "guesses",
            "patterns": "ways",
            "certainty": "sure",
            "responsibility": "duty",
            "adapting": "changing",
            "accepting": "taking",
            "journeys": "trips",
            "countless": "many",
            "invisible": "unseen",
            "imprint": "mark",
            "particles": "bits",
            "suspended": "hanging",
            "memories": "thoughts",
            "filtered": "passed",
            "illuminating": "lighting",
            "drifted": "floated",
            "weather-worn": "old",
            "abandoned": "empty",
            "functioned": "worked",
            "command": "control",
            "landscape": "land",
            "lingering": "lasting",
            "presence": "feeling",
            "governed": "controlled",
            "persist": "continue",
            "disappeared": "gone",
            "marshland": "wet land",
            "transformed": "changed",
            "balanced": "even",
            "depended": "relied",
            "adjusted": "changed",
            "monitored": "watched",
            "migratory": "moving",
            "ancient": "old",
            "routes": "paths",
            "triumph": "success",
            "compromise": "agreement",
            "intention": "plan",
            "consequence": "result",
            "residents": "people",
            "freezing": "stopping",
            "alongside": "with",
            "secure": "safe",
        }

    def analyze_complexity(self, sentence: str) -> Dict[str, float]:
        """
        Analyze sentence complexity using multiple metrics.
        """
        return {
            'flesch_kincaid': textstat.flesch_kincaid_grade(sentence),
            'flesch_reading_ease': textstat.flesch_reading_ease(sentence),
            'sentence_length': len(word_tokenize(sentence)),
            'syllable_count': textstat.syllable_count(sentence),
            'difficult_words': textstat.difficult_words(sentence),
        }

    def is_complex(self, sentence: str) -> bool:
        """
        Determine if sentence needs simplification for B1 level.
        """
        metrics = self.analyze_complexity(sentence)

        # Check against B1 thresholds
        if metrics['flesch_kincaid'] > self.max_flesch_kincaid:
            return True
        if metrics['flesch_reading_ease'] < self.min_flesch_reading_ease:
            return True
        if metrics['sentence_length'] > self.max_sentence_length:
            return True

        return False

    def split_long_sentence(self, sentence: str) -> List[str]:
        """
        Split long sentences at conjunctions or commas.
        """
        word_count = len(word_tokenize(sentence))
        if word_count <= self.max_sentence_length:
            return [sentence]

        # Split at conjunctions first
        conjunctions = ['and', 'but', 'or', 'so', 'because', 'although', 'while', 'yet']
        for conj in conjunctions:
            if f' {conj} ' in sentence.lower():
                parts = re.split(rf'\s+{conj}\s+', sentence, flags=re.IGNORECASE)
                if len(parts) > 1:
                    result = []
                    for part in parts:
                        part = part.strip()
                        if part:
                            # Recursively split if still too long
                            sub_parts = self.split_long_sentence(part)
                            result.extend(sub_parts)
                    # Ensure proper punctuation (only add period if not already ending with one)
                    result = [s.rstrip(',') + '.' if not s.rstrip().endswith(('.', ';', '?', '!')) else s.rstrip() for s in result]
                    return result

        # Split at commas if no conjunctions
        if ',' in sentence:
            parts = sentence.split(',')
            result = []
            current = parts[0].strip()
            for part in parts[1:]:
                part = part.strip()
                if part:
                    combined = current + ', ' + part
                    if len(word_tokenize(combined)) <= self.max_sentence_length:
                        current = combined
                    else:
                        if current:
                            result.append(current)
                        current = part
            if current:
                result.append(current)
            # Ensure proper punctuation (only add period if not already ending with one)
            result = [s.rstrip(',') + '.' if not s.rstrip().endswith(('.', ';', '?', '!')) else s.rstrip() for s in result]
            return result

        # Split at semicolons
        if ';' in sentence:
            parts = sentence.split(';')
            result = []
            for part in parts:
                part = part.strip()
                if part:
                    result.append(part)
            # Ensure proper punctuation (only add period if not already ending with one)
            result = [s.rstrip(',') + '.' if not s.rstrip().endswith(('.', ';', '?', '!')) else s.rstrip() for s in result]
            return result

        # If still too long, split at word boundaries
        words = word_tokenize(sentence)
        result = []
        current = []
        current_count = 0
        for word in words:
            current.append(word)
            current_count += 1
            if current_count >= self.max_sentence_length:
                result.append(' '.join(current))
                current = []
                current_count = 0
        if current:
            result.append(' '.join(current))

        return result

    def replace_difficult_words(self, sentence: str) -> str:
        """
        Replace difficult words with simpler alternatives.
        """
        words = word_tokenize(sentence)
        result = []

        for word in words:
            lower_word = word.lower()
            if lower_word in self.word_replacements:
                replacement = self.word_replacements[lower_word]
                # Preserve capitalization
                if word[0].isupper():
                    replacement = replacement.capitalize()
                result.append(replacement)
            else:
                result.append(word)

        # Reconstruct sentence with proper spacing
        result_str = ' '.join(result)
        # Fix spacing around punctuation
        result_str = re.sub(r'\s+([.,;:!?])', r'\1', result_str)
        result_str = re.sub(r'([.,;:!?])\s+', r'\1 ', result_str)
        return result_str

    def convert_passive_to_active(self, sentence: str) -> str:
        """
        Convert passive voice to active voice where possible.
        """
        # Simple passive detection and conversion
        # Pattern: subject + be + past participle + by + agent
        passive_pattern = r'(\w+)\s+(is|are|was|were|be|been|being)\s+(\w+ed|\w+n)\s+by\s+(\w+)'
        match = re.search(passive_pattern, sentence, re.IGNORECASE)

        if match:
            subject = match.group(1)
            verb = match.group(3)
            agent = match.group(4)

            # Convert past participle to simple past for active
            if verb.endswith('ed'):
                active_verb = verb[:-1] if verb.endswith('ied') else verb[:-2] + 'e' if verb.endswith('eed') else verb[:-2]
            elif verb.endswith('n'):
                active_verb = verb[:-1] + 'e' if verb.endswith('en') else verb[:-1]
            else:
                active_verb = verb

            return re.sub(passive_pattern, f'{agent} {active_verb}s {subject}', sentence, flags=re.IGNORECASE)

        return sentence

    def simplify_sentence(self, sentence: str) -> str:
        """
        Apply all simplification techniques to a sentence.
        """
        original = sentence

        # Step 1: Replace difficult words first
        sentence = self.replace_difficult_words(sentence)

        # Step 2: Split long sentences
        sentences = self.split_long_sentence(sentence)
        if len(sentences) > 1:
            # Apply simplification to each split sentence
            simplified_parts = []
            for sent in sentences:
                sent = self.convert_passive_to_active(sent)
                # Remove trailing punctuation before joining
                sent = sent.rstrip('.;?!')
                # Capitalize first letter
                sent = sent.strip()
                if sent:
                    sent = sent[0].upper() + sent[1:]
                simplified_parts.append(sent)
            return '. '.join(simplified_parts) + '.'

        # Step 3: Convert passive to active
        sentence = self.convert_passive_to_active(sentence)

        # Step 4: Split at semicolons if still too complex
        if self.is_complex(sentence) and ';' in sentence:
            parts = sentence.split(';')
            if len(parts) > 1:
                simplified_parts = []
                for part in parts:
                    part = part.strip().rstrip('.;?!')
                    if part:
                        part = part[0].upper() + part[1:]
                    simplified_parts.append(part)
                return '. '.join(simplified_parts) + '.'

        return sentence

    def process_text(self, text: str) -> Tuple[str, List[Dict]]:
        """
        Process entire text and return simplified version with change log.
        """
        sentences = sent_tokenize(text)
        simplified_sentences = []
        changes = []

        for i, sentence in enumerate(sentences):
            if self.is_complex(sentence):
                simplified = self.simplify_sentence(sentence)
                simplified_sentences.append(simplified)

                if simplified != sentence:
                    changes.append({
                        'original': sentence,
                        'simplified': simplified,
                        'complexity_before': self.analyze_complexity(sentence),
                        'complexity_after': self.analyze_complexity(simplified)
                    })
            else:
                simplified_sentences.append(sentence)

        return ' '.join(simplified_sentences), changes


def main():
    """
    Command line interface for sentence simplification.
    """
    if len(sys.argv) != 2:
        print("Usage: python sentence_simplifier.py <input_file.txt>")
        sys.exit(1)

    input_file = sys.argv[1]
    if not input_file.endswith('.txt'):
        print("Error: Input file must be a .txt file")
        sys.exit(1)

    try:
        with open(input_file, 'r', encoding='utf-8') as f:
            text = f.read()

        simplifier = SentenceSimplifier()
        simplified_text, changes = simplifier.process_text(text)

        # Write simplified text
        output_file = input_file.replace('.txt', '_simplified.txt')
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(simplified_text)

        # Write change log
        log_file = input_file.replace('.txt', '_changes.log')
        with open(log_file, 'w', encoding='utf-8') as f:
            f.write(f"Sentence Simplification Report for B1 Level (Penguin Readers Level 3-4)\n")
            f.write(f"Original file: {input_file}\n")
            f.write(f"Simplified file: {output_file}\n")
            f.write(f"Total sentences processed: {len(sent_tokenize(text))}\n")
            f.write(f"Sentences simplified: {len(changes)}\n\n")
            f.write("=" * 80 + "\n\n")

            for i, change in enumerate(changes, 1):
                f.write(f"Change {i}:\n")
                f.write(f"  Original: {change['original']}\n")
                f.write(f"  Simplified: {change['simplified']}\n")
                f.write(f"  Complexity reduction: FK {change['complexity_before']['flesch_kincaid']:.1f} -> {change['complexity_after']['flesch_kincaid']:.1f}\n")
                f.write(f"  Length: {change['complexity_before']['sentence_length']} -> {change['complexity_after']['sentence_length']} words\n\n")

        print(f"Simplification complete!")
        print(f"Original: {input_file}")
        print(f"Simplified: {output_file}")
        print(f"Changes log: {log_file}")
        print(f"Sentences simplified: {len(changes)}")

    except FileNotFoundError:
        print(f"Error: File '{input_file}' not found")
        sys.exit(1)
    except Exception as e:
        print(f"Error: {str(e)}")
        sys.exit(1)


if __name__ == "__main__":
    main()