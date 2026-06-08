'''
IMPORTS
'''
 
import bs4
import csv
import operator
import re
import requests
import string
import time
 
'''
UTILITIES
'''
 
def get_article(title):
    baseURL = 'https://en.wikipedia.org/wiki/'
    fullURL = baseURL + title.replace(' ', '_')
    headers = {
        'User-Agent': 'WikipediaScript/1.0'
    }
    response = requests.get(fullURL, headers=headers)
    try:
        response.raise_for_status()
        return response.text
    except:
        print('Error: likely, the article was not found.')
        return None
 
 
def extract_text(raw):
    document = bs4.BeautifulSoup(raw, 'html.parser')
    paragraphs = document.select('p')
    text = ''
    for para in paragraphs:
        text += para.getText() + ' '
    # items = document.select('li')
    # for item in items:
    #     text += item.getText() + '. '
    return text
 
 
def remove_characters(word, characters):
    for ch in characters:
        word = word.replace(ch, '')
    return word
 
 
def sort_dictionary(dictionary):
    return sorted(dictionary.items(), key=operator.itemgetter(1), reverse=True)
 
 
def get_valence_dictionary(filename):
    file = open(filename)
    reader = csv.reader(file, delimiter='\t')
    lines = list(reader)
    valence = {}
    for line in lines:
        valence[line[0]] = float(line[1])
    file.close()
    return valence
 
'''
ANALYSIS
'''
 
def num_words(text):
    return len(text.split())
 
 
def citations(text):
    matches = re.findall(r'\[(\d+)\]', text)
    max_ref = 0
    for match in matches:
        num = int(match)
        if num > max_ref:
            max_ref = num
    return (max_ref, len(matches))
 
 
def entity_analysis(text, num):
    word_counts = {}
    words = text.split()
    ignore_next = False
    titles = ['Mr.', 'Mrs.', 'Ms.', 'Prof.', 'Dr.']
    ignore = ['The', 'An', 'On', 'Of', 'At', 'With', 'He', 'She', 'By', 'And']
    for w in words:
        if ignore_next == True:
            ignore_next = False
        else:
            if w not in titles and ('.' in w or '?' in w or '!' in w):
                ignore_next = True
            w = remove_characters(w, string.punctuation + string.digits)
            if len(w) > 1 and w[0].isupper() and w not in ignore:
                if w in word_counts:
                    word_counts[w] += 1
                else:
                    word_counts[w] = 1
    return sort_dictionary(word_counts)[:num]
 
 
def sentiment_analysis(text, valence, num):
    sentences = text.split('.')
    sentence_scores = {}
    for sentence in sentences:
        score = 0
        words = sentence.split()
        for word in words:
            word = remove_characters(word, string.punctuation + string.digits)
            word = word.lower()
            score += valence.get(word, 0)
        sentence_scores[sentence] = round(score, 1)
    sentence_list = sort_dictionary(sentence_scores)
    return (sentence_list[:num], sentence_list[-num:])
 
def create_report(title, num_entities, num_sentences, emotion_file):
    print(f'Retrieving "{title}" ... ', end='')
    start_time = time.time()
    raw = get_article(title)
    end_time = time.time()
    elapsed = round(1000 * (end_time - start_time))
    print(f'DONE ({elapsed} ms)')
 
    if raw is None:
        return
    
    print('\nExtracting text ... ', end='')
    start_time = time.time()
    text = extract_text(raw)
    end_time = time.time()
    elapsed = round(1000 * (end_time - start_time))
    print(f'DONE ({elapsed} ms)')
 
    print('\nPerforming analysis ... ', end='')
    start_time = time.time()
    word_count = num_words(text)
    reference_info = citations(text)
    entities = entity_analysis(text, num_entities)
    valence = get_valence_dictionary(emotion_file)
    sentences = sentiment_analysis(text, valence, num_sentences)
    end_time = time.time()
    elapsed = round(1000 * (end_time - start_time))
    print(f'DONE ({elapsed} ms)')
 
    print('\n===== PRIMARY ANALYSIS =====\n')
    print(f'Length (words): {word_count}')
    print(f'Unique references: {reference_info[0]}')
    print(f'Citations: {reference_info[1]}')
    print(f'Words per citation: {round(word_count / reference_info[1], 1)}')
 
    print('\n===== ENTITY ANALYSIS =====\n')
    print(f'The {num_entities} most frequent capitalized words:\n')
    for pair in entities:
        print(f'{pair[1]}\t{pair[0]}')
 
    print('\n===== SENTIMENT ANALYSIS =====\n')
    print(f'The {num_sentences} most positive sentences:\n')
    for pair in sentences[0]:
        print(f'{pair[1]}\t{pair[0]}')
    print(f'The {num_sentences} most negative sentences:\n')
    for pair in sentences[1]:
        print(f'{pair[1]}\t{pair[0]}')
 
def main():
    title = input('Article to analyze: ')
    num_entities = int(input('Number of capitalized words: '))
    num_sentences = int(input('Number of positive and negative sentences: '))
    create_report(title, num_entities, num_sentences, 'emotion.txt')
 
main()
