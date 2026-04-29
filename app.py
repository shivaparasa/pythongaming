from flask import Flask, render_template, request, session, jsonify
import random
import os
import string
from datetime import datetime

app = Flask(__name__)
app.secret_key = os.urandom(24)

class NumberGame:
    def __init__(self):
        self.secret_number = None
        self.attempts = 0
        self.max_attempts = 10
        self.game_over = False
        self.message = ""
        self.min_range = 1
        self.max_range = 100
        self.score = 0
        self.hints_used = 0
        
    def start_new_game(self):
        self.secret_number = random.randint(self.min_range, self.max_range)
        self.attempts = 0
        self.game_over = False
        self.score = 100
        self.hints_used = 0
        self.message = f"🎯 Guess a number between {self.min_range} and {self.max_range}! You have {self.max_attempts} attempts. Score: {self.score}"
        return self.message
    
    def get_hint(self):
        if self.game_over:
            return "Game is over! Start a new game."
        
        if self.hints_used >= 2:
            return "You've used both hints! Keep guessing!"
        
        self.hints_used += 1
        self.score -= 10
        
        if self.secret_number % 2 == 0:
            hint = f"The number is even. (Hint used: {self.hints_used}/2)"
        else:
            hint = f"The number is odd. (Hint used: {self.hints_used}/2)"
        
        return hint
    
    def make_guess(self, guess):
        if self.game_over:
            return "Game is over! Start a new game.", self.score
        
        if self.attempts >= self.max_attempts:
            self.game_over = True
            return f"❌ Game Over! You've used all {self.max_attempts} attempts. The number was {self.secret_number}. Your final score: {self.score}", self.score
        
        self.attempts += 1
        
        try:
            guess_num = int(guess)
        except ValueError:
            return f"❌ Invalid input! Please enter a number between {self.min_range} and {self.max_range}.", self.score
        
        if guess_num < self.min_range or guess_num > self.max_range:
            return f"❌ Please guess a number between {self.min_range} and {self.max_range}!", self.score
        
        if guess_num < self.secret_number:
            remaining = self.max_attempts - self.attempts
            return f"📈 Too low! Attempts: {self.attempts}/{self.max_attempts}. {remaining} attempts left. Score: {self.score}", self.score
        elif guess_num > self.secret_number:
            remaining = self.max_attempts - self.attempts
            return f"📉 Too high! Attempts: {self.attempts}/{self.max_attempts}. {remaining} attempts left. Score: {self.score}", self.score
        else:
            self.game_over = True
            points_earned = self.score + (self.max_attempts - self.attempts + 1) * 10
            self.score = points_earned
            return f"🎉 CONGRATULATIONS! You guessed {self.secret_number} in {self.attempts} attempts! Score: {self.score} points! 🎉", self.score
    
    def get_game_state(self):
        return {
            'type': 'number',
            'game_over': self.game_over,
            'attempts': self.attempts,
            'max_attempts': self.max_attempts,
            'message': self.message,
            'min_range': self.min_range,
            'max_range': self.max_range,
            'score': self.score,
            'hints_used': self.hints_used
        }

class WordFindingGame:
    def __init__(self):
        # Telugu Movies Dictionary (Movie Name: Hero/Heroine Name as hint)
        self.words_db = {
            # 2010-2015 Movies
            'magadheera': 'Hero: Ram Charan, Heroine: Kajal Agarwal',
            'simha': 'Hero: Balakrishna, Heroine: Nayanthara, Sneha Ullal',
            'ye maaya chesave': 'Hero: Naga Chaitanya, Heroine: Samantha',
            'maryada ramanna': 'Hero: Sunil, Heroine: Saloni',
            'brindavanam': 'Hero: Jr NTR, Heroine: Kajal Agarwal, Samantha',
            'khaleja': 'Hero: Mahesh Babu, Heroine: Anushka Shetty',
            'darling': 'Hero: Prabhas, Heroine: Kajal Agarwal',
            'dookudu': 'Hero: Mahesh Babu, Heroine: Samantha',
            'mr perfect': 'Hero: Prabhas, Heroine: Kajal Agarwal, Taapsee',
            'eega': 'Hero: Nani, Heroine: Samantha',
            'gabbar singh': 'Hero: Pawan Kalyan, Heroine: Shruti Haasan',
            'baadshah': 'Hero: Jr NTR, Heroine: Kajal Agarwal',
            'mirchi': 'Hero: Prabhas, Heroine: Anushka Shetty, Richa Gangopadhyay',
            'attarintiki daredi': 'Hero: Pawan Kalyan, Heroine: Samantha, Pranitha',
            '1 nenokkadine': 'Hero: Mahesh Babu, Heroine: Kriti Sanon',
            'manam': 'Hero: Naga Chaitanya, Heroine: Samantha, Shriya',
            'race gurram': 'Hero: Allu Arjun, Heroine: Shruti Haasan',
            
            # 2015-2020 Movies
            'baahubali the beginning': 'Hero: Prabhas, Heroine: Tamannaah, Anushka',
            'srimanthudu': 'Hero: Mahesh Babu, Heroine: Shruti Haasan',
            'nannaku prematho': 'Hero: Jr NTR, Heroine: Rakul Preet Singh',
            'sarrainodu': 'Hero: Allu Arjun, Heroine: Rakul Preet Singh, Catherine',
            'janatha garage': 'Hero: Jr NTR, Heroine: Samantha',
            'baahubali 2 the conclusion': 'Hero: Prabhas, Heroine: Anushka, Tamannaah',
            'fidaa': 'Hero: Varun Tej, Heroine: Sai Pallavi',
            'aravinda sametha': 'Hero: Jr NTR, Heroine: Pooja Hegde',
            'rangasthalam': 'Hero: Ram Charan, Heroine: Samantha',
            'bharat ane nenu': 'Hero: Mahesh Babu, Heroine: Kiara Advani',
            'mahanati': 'Hero: Keerthy Suresh as Savitri, Hero: Dulquer Salmaan',
            'geetha govindam': 'Hero: Vijay Deverakonda, Heroine: Rashmika',
            'taxiwala': 'Hero: Vijay Deverakonda, Heroine: Priyanka Jawalkar',
            'nani gang leader': 'Hero: Nani, Heroine: Priyanka Arul Mohan',
            
            # 2020-2025 Movies
            'ala vaikunthapurramuloo': 'Hero: Allu Arjun, Heroine: Pooja Hegde',
            'sarileru neekevvaru': 'Hero: Mahesh Babu, Heroine: Rashmika Mandanna',
            'bheeshma': 'Hero: Nithiin, Heroine: Rashmika Mandanna',
            'v': 'Hero: Nani, Heroine: Sudheer Babu, Nivetha Thomas',
            'jathi ratnalu': 'Hero: Naveen Polishetty, Heroine: Priyanka Jawalkar',
            'pushpa the rise': 'Hero: Allu Arjun, Heroine: Rashmika Mandanna',
            'akhanda': 'Hero: Balakrishna, Heroine: Pragya Jaiswal',
            'rrr': 'Hero: Jr NTR, Ram Charan, Heroine: Alia Bhatt, Olivia Morris',
            'radhe shyam': 'Hero: Prabhas, Heroine: Pooja Hegde',
            'sarkaru vaari paata': 'Hero: Mahesh Babu, Heroine: Keerthy Suresh',
            'major': 'Hero: Adivi Sesh, Heroine: Saiee Manjrekar, Sobhita',
            'bimbisara': 'Hero: Kalyan Ram, Heroine: Catherine Tresa',
            'sita ramam': 'Hero: Dulquer Salmaan, Heroine: Mrunal Thakur',
            'kgf chapter 2': 'Hero: Yash, Heroine: Srinidhi Shetty',
            'vikram': 'Hero: Kamal Haasan, Heroine: Vijay Sethupathi, Fahadh',
            'karthikeya 2': 'Hero: Nikhil Siddharth, Heroine: Anupama Parameswaran',
            'godfather': 'Hero: Chiranjeevi, Heroine: Nayanthara, Salman Khan',
            'walter veerayya': 'Hero: Chiranjeevi, Heroine: Shruti Haasan',
            'veer simha reddy': 'Hero: Balakrishna, Heroine: Honey Rose',
            'waltair veerayya': 'Hero: Chiranjeevi, Heroine: Ravi Teja, Shruti',
            'dasara': 'Hero: Nani, Heroine: Keerthy Suresh',
            'viral fever': 'Hero: Naga Shaurya, Heroine: Ritu Varma',
            'virupaksha': 'Hero: Sai Dharam Tej, Heroine: Samyuktha',
            'samajavaragamana': 'Hero: Sree Vishnu, Heroine: Reba Monica John',
            'baby': 'Hero: Anand Deverakonda, Heroine: Vaishnavi Chaitanya',
            'mad': 'Hero: Narne Nithin, Heroine: Ram Nithin, Sangeeth Shobhan',
            
            # 2024-2026 Upcoming/Released Movies
            'guntur kaaram': 'Hero: Mahesh Babu, Heroine: Sreeleela, Meenakshi',
            'salaar': 'Hero: Prabhas, Heroine: Prithviraj, Shruti Haasan',
            'devara': 'Hero: Jr NTR, Heroine: Janhvi Kapoor, Saif Ali Khan',
            'project k': 'Hero: Prabhas, Heroine: Deepika Padukone, Amitabh',
            'pushpa 2 the rule': 'Hero: Allu Arjun, Heroine: Rashmika Mandanna',
            'kalki 2898 ad': 'Hero: Prabhas, Heroine: Deepika Padukone, Amitabh',
            'family star': 'Hero: Vijay Deverakonda, Heroine: Mrunal Thakur',
            'bharateeyans 2': 'Hero: Kamal Haasan, Heroine: Rakul Preet Singh',
            'merry christmas': 'Hero: Vijay Sethupathi, Heroine: Katrina Kaif',
            'nani 30': 'Hero: Nani, Heroine: Sai Pallavi',
            'dhamaka': 'Hero: Ravi Teja, Heroine: Sreeleela',
            'gamanam': 'Hero: Shiva Kandukuri, Heroine: Priya Anand',
            'mukunda': 'Hero: Varun Tej, Heroine: Pooja Hegde',
            'kannappa': 'Hero: Vishal Manikandan, Heroine: Nayanthara',
            'hari hara veera mallu': 'Hero: Pawan Kalyan, Heroine: Nidhhi Agerwal',
            'og': 'Hero: Pawan Kalyan, Heroine: Priyanka Arul Mohan',
            'ssmb 29': 'Hero: Mahesh Babu, Director: SS Rajamouli',
            'nc 22': 'Hero: Naga Chaitanya, Heroine: Sai Pallavi',
            'vd 12': 'Hero: Vijay Deverakonda, Heroine: Bhagyashri Borse',
            'game changer': 'Hero: Ram Charan, Heroine: Kiara Advani',
            'rc 16': 'Hero: Ram Charan, Director: Buchi Babu Sana',
            'dragon': 'Hero: Pradeep Ranganathan, Heroine: Anupama Parameswaran',
            'love today 2': 'Hero: Pradeep Ranganathan, Heroine: Krithi Shetty',
            'indian 3': 'Hero: Kamal Haasan, Heroine: Kajal Agarwal',
            'thug life': 'Hero: Kamal Haasan, Heroine: Trisha, Dulquer Salmaan',
            'coolie': 'Hero: Rajinikanth, Heroine: Aishwarya Rai, Nagarjuna',
            'viduthalai 2': 'Hero: Vijay Sethupathi, Heroine: Manju Warrier',
            'aanandhapuram 2025': 'Hero: Nivin Pauly, Heroine: Anu Emmanuel',
            'bison kaalamaadan': 'Hero: Rana Daggubati, Heroine: Sai Pallavi',
            'kantara chapter 1': 'Hero: Rishab Shetty, Director: Anup Bhandari',
        }
        
        self.current_word = None
        self.current_hint = None
        self.scrambled_word = None
        self.attempts = 0
        self.max_attempts = 8
        self.game_over = False
        self.message = ""
        self.score = 100
        self.hints_used = 0
        
    def start_new_game(self):
        self.current_word, self.current_hint = random.choice(list(self.words_db.items()))
        self.scrambled_word = self.scramble_word(self.current_word)
        self.attempts = 0
        self.game_over = False
        self.score = 100
        self.hints_used = 0
        self.message = f"🎬 TELUGU MOVIE QUIZ! Unscramble the movie name: '{self.scrambled_word}'\n📝 Hint: {self.current_hint}\n⭐ Score: {self.score} | Attempts: {self.attempts}/{self.max_attempts}"
        return self.message
    
    def scramble_word(self, word):
        # Remove spaces for scrambling, add back later
        if ' ' in word:
            parts = word.split(' ')
            scrambled_parts = []
            for part in parts:
                word_list = list(part)
                scrambled = word_list[:]
                while scrambled == word_list and len(part) > 1:
                    random.shuffle(scrambled)
                scrambled_parts.append(''.join(scrambled))
            return ' '.join(scrambled_parts)
        else:
            word_list = list(word)
            scrambled = word_list[:]
            while scrambled == word_list and len(word) > 1:
                random.shuffle(scrambled)
            return ''.join(scrambled)
    
    def get_hint(self):
        if self.game_over:
            return "Game is over! Start a new game."
        
        if self.hints_used >= 2:
            return "You've used both hints! Keep guessing!"
        
        self.hints_used += 1
        self.score -= 10
        
        # Provide better hints for Telugu movies
        if self.hints_used == 1:
            # First hint: Show first letter and length
            hint = f"💡 The movie name starts with '{self.current_word[0].upper()}' and has {len(self.current_word)} letters/spaces. (Hint used: {self.hints_used}/2)"
        else:
            # Second hint: Show more info from the original hint
            hint = f"💡 Additional clue: {self.current_hint[:50]}... (Hint used: {self.hints_used}/2)"
        
        return hint
    
    def make_guess(self, guess):
        if self.game_over:
            return "Game is over! Start a new game.", self.score
        
        if self.attempts >= self.max_attempts:
            self.game_over = True
            return f"❌ Game Over! The movie was '{self.current_word.upper()}'. Better luck next time! Your final score: {self.score}", self.score
        
        self.attempts += 1
        
        if guess.lower().strip() == self.current_word.lower():
            self.game_over = True
            points_earned = self.score + (self.max_attempts - self.attempts + 1) * 20
            self.score = points_earned
            return f"🎉🎬 EXCELLENT! '{self.current_word.upper()}' is correct! You know your Tollywood! Score: {self.score} points! 🎉", self.score
        else:
            remaining = self.max_attempts - self.attempts
            return f"❌ '{guess}' is not correct! Attempts: {self.attempts}/{self.max_attempts}. {remaining} attempts left. Score: {self.score}", self.score
    
    def get_game_state(self):
        return {
            'type': 'word',
            'game_over': self.game_over,
            'attempts': self.attempts,
            'max_attempts': self.max_attempts,
            'message': self.message,
            'scrambled_word': self.scrambled_word,
            'hint': self.current_hint,
            'score': self.score,
            'hints_used': self.hints_used,
            'word_length': len(self.current_word) if self.current_word else 0
        }

# Store game instances per session
games = {}

def get_game(session_id):
    if session_id not in games:
        games[session_id] = {'active_game': None, 'game_type': None}
    return games[session_id]

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/select_game', methods=['POST'])
def select_game():
    session_id = request.headers.get('X-Session-ID', 'default')
    data = request.get_json()
    game_type = data.get('game_type')
    
    session_data = get_game(session_id)
    
    if game_type == 'number':
        session_data['active_game'] = NumberGame()
        session_data['game_type'] = 'number'
    elif game_type == 'word':
        session_data['active_game'] = WordFindingGame()
        session_data['game_type'] = 'word'
    else:
        return jsonify({'error': 'Invalid game type'}), 400
    
    session_data['active_game'].start_new_game()
    return jsonify(session_data['active_game'].get_game_state())

@app.route('/new_game', methods=['POST'])
def new_game():
    session_id = request.headers.get('X-Session-ID', 'default')
    session_data = get_game(session_id)
    
    if session_data['active_game']:
        session_data['active_game'].start_new_game()
        return jsonify(session_data['active_game'].get_game_state())
    else:
        return jsonify({'error': 'No game selected'}), 400

@app.route('/guess', methods=['POST'])
def guess():
    session_id = request.headers.get('X-Session-ID', 'default')
    session_data = get_game(session_id)
    
    if not session_data['active_game']:
        return jsonify({'error': 'No game selected'}), 400
    
    data = request.get_json()
    guess_value = data.get('guess', '')
    
    result_message, score = session_data['active_game'].make_guess(guess_value)
    session_data['active_game'].message = result_message
    
    return jsonify({
        'message': result_message,
        'game_state': session_data['active_game'].get_game_state()
    })

@app.route('/hint', methods=['POST'])
def hint():
    session_id = request.headers.get('X-Session-ID', 'default')
    session_data = get_game(session_id)
    
    if not session_data['active_game']:
        return jsonify({'error': 'No game selected'}), 400
    
    hint_message = session_data['active_game'].get_hint()
    
    return jsonify({
        'message': hint_message,
        'game_state': session_data['active_game'].get_game_state()
    })

@app.route('/game_state', methods=['GET'])
def game_state():
    session_id = request.headers.get('X-Session-ID', 'default')
    session_data = get_game(session_id)
    
    if not session_data['active_game']:
        return jsonify({'error': 'No game selected', 'game_selected': False})
    
    return jsonify(session_data['active_game'].get_game_state())

@app.route('/leaderboard', methods=['GET'])
def leaderboard():
    """Get top scores (in-memory, resets on server restart)"""
    if not hasattr(app, 'scores'):
        app.scores = []
    
    # Sort by score and return top 10
    sorted_scores = sorted(app.scores, key=lambda x: x['score'], reverse=True)[:10]
    return jsonify(sorted_scores)

@app.route('/save_score', methods=['POST'])
def save_score():
    session_id = request.headers.get('X-Session-ID', 'default')
    data = request.get_json()
    session_data = get_game(session_id)
    
    if not session_data['active_game']:
        return jsonify({'error': 'No game selected'}), 400
    
    if not hasattr(app, 'scores'):
        app.scores = []
    
    game_state = session_data['active_game'].get_game_state()
    if game_state['game_over']:
        app.scores.append({
            'session_id': session_id[:8],
            'score': game_state['score'],
            'game_type': game_state['type'],
            'attempts_used': game_state['attempts'],
            'date': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        })
        # Keep only last 50 scores
        app.scores = app.scores[-50:]
        return jsonify({'success': True, 'message': 'Score saved!'})
    
    return jsonify({'success': False, 'message': 'Complete the game first!'})

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=False)
