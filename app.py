# app.py

from flask import Flask, render_template, request, jsonify
from trie import Trie
import bisect
import requests
from bs4 import BeautifulSoup

app = Flask(__name__)

def load_words(filename="words.txt"):
    with open(filename) as f:
        words = [line.strip().lower() for line in f if line.strip()]
    words.sort()
    return words

words = load_words()
trie = Trie()
for word in words:
    trie.insert(word)

def binary_search_word(arr, target):
    index = bisect.bisect_left(arr, target)
    return index != len(arr) and arr[index] == target

def edit_distance(s1, s2):
    dp = [[0]*(len(s2)+1) for _ in range(len(s1)+1)]
    for i in range(len(s1)+1):
        for j in range(len(s2)+1):
            if i == 0: dp[i][j] = j
            elif j == 0: dp[i][j] = i
            elif s1[i-1] == s2[j-1]: dp[i][j] = dp[i-1][j-1]
            else: dp[i][j] = 1 + min(dp[i-1][j], dp[i][j-1], dp[i-1][j-1])
    return dp[-1][-1]

def get_best_suggestion(word, word_list):
    best_word = None
    min_dist = float('inf')
    
    for w in word_list:
        dist = edit_distance(word, w)
        if dist < min_dist:
            min_dist = dist
            best_word = w
            if min_dist == 1: 
                break
    return best_word if min_dist <= 2 else None

def fetch_definition(word):
    if not word:
        return "Definition not available."
    
    # Using the Free Dictionary API (no API key required)
    url = f"https://api.dictionaryapi.dev/api/v2/entries/en/{word}"
    
    try:
        res = requests.get(url, timeout=5)
        res.raise_for_status()
        data = res.json()
        
        # The API returns a list; extract the first definition
        definition = data[0]['meanings'][0]['definitions'][0]['definition']
        return definition
        
    except requests.exceptions.HTTPError:
        return f"Could not find a definition for '{word}'."
    except Exception as e:
        print(f"Error: {e}")
        return "Error: Could not connect to the dictionary service."



@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/lookup', methods=['POST'])
def lookup():
    data = request.get_json()
    word = data.get('word', '').lower().strip()
    if not word:
        return jsonify({'found': False, 'suggestion': None, 'definition': 'Please enter a word.'})
        
    if binary_search_word(words, word):
        return jsonify({
            'found': True,
            'word': word,
            'suggestion': None, 
            'definition': fetch_definition(word)
        })
    else:
        suggestion = get_best_suggestion(word, words)
        definition = fetch_definition(suggestion) if suggestion else ''
        return jsonify({
            'found': False,
            'word': word,
            'suggestion': suggestion, 
            'definition': definition
        })

@app.route('/api/suggest-prefix', methods=['POST'])
def suggest_prefix():
    data = request.get_json()
    prefix = data.get('prefix', '').strip().lower()
    if not prefix:
        return jsonify({'suggestions': []})
    
    results = trie.starts_with(prefix)
    return jsonify({'suggestions': results[:20]}) 

if __name__ == '__main__':
    app.run(debug=True)