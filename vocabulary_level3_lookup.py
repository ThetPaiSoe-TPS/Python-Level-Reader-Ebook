"""
Vocabulary Level-3 Lookup Tool
==============================
This tool:
1. Reads text from a .txt file (user input)
2. Finds vocabulary words (words in **bold**)
3. Checks if they match Level-3 vocabulary
4. Shows only their meaning for Level-3 words using ONLINE definitions

Usage:
    python vocabulary_level3_lookup.py <input_file.txt>
    
Example:
    python vocabulary_level3_lookup.py my_text.txt
"""

import os
import re
import sys
import requests
from typing import List, Tuple, Optional, Dict


# Level-3 vocabulary words (common advanced English words)
LEVEL3_VOCABULARY = {
    'abandon', 'ability', 'absence', 'absolute', 'abstract', 'abundant',
    'academic', 'access', 'accident', 'accommodation', 'accompany', 'according',
    'account', 'accumulate', 'accurate', 'achieve', 'acknowledgment', 'acquire',
    'adapt', 'adequate', 'adjacent', 'adjust', 'administration', 'adult',
    'advocate', 'affect', 'afford', 'afterwards', 'agency', 'agenda',
    'aggregate', 'aid', 'albeit', 'allocate', 'alter', 'alternative',
    'ambiguous', 'amend', 'analyze', 'ancient', 'annual', 'anticipate',
    'apparent', 'append', 'appreciate', 'approach', 'appropriate', 'approximate',
    'arbitrary', 'aspect', 'assemble', 'assess', 'asset', 'assign',
    'assist', 'associate', 'assume', 'assure', 'attach', 'attain',
    'attempt', 'attend', 'attitude', 'attribute', 'authority', 'automatic',
    'available', 'aware', 'behalf', 'behave', 'benefit', 'bias',
    'bind', 'brief', 'broad', 'bulk', 'capable', 'capacity',
    'category', 'cease', 'central', 'challenge', 'champion', 'channel',
    'chapter', 'characteristic', 'charge', 'circumstance', 'cite', 'civil',
    'clarify', 'classic', 'clause', 'clear', 'clearly', 'client',
    'cluster', 'code', 'collapse', 'colleague', 'column', 'combat',
    'combine', 'command', 'comment', 'commercial', 'commission', 'commit',
    'committee', 'commodity', 'communicate', 'community', 'compatible', 'compensate',
    'compile', 'complement', 'complex', 'component', 'compose', 'comprehensive',
    'comprise', 'compute', 'conceive', 'concentrate', 'concept', 'concern',
    'concession', 'conclude', 'conclusion', 'concrete', 'condition', 'conduct',
    'confine', 'confirm', 'conflict', 'confuse', 'congress', 'conjunction',
    'connect', 'consequence', 'conservation', 'consider', 'consistent', 'consolidate',
    'constitute', 'construct', 'consult', 'consume', 'contact', 'contain',
    'contemporary', 'content', 'context', 'contract', 'contrast', 'contribute',
    'control', 'convenience', 'convention', 'conventional', 'conversation', 'convert',
    'convey', 'convince', 'cooperate', 'coordinate', 'core', 'corporate',
    'correspond', 'corridor', 'council', 'counsel', 'counter', 'county',
    'couple', 'course', 'cover', 'create', 'credit', 'crisis',
    'criteria', 'critic', 'critical', 'criticism', 'culture', 'currency',
    'current', 'curve', 'cycle', 'damage', 'damp', 'data',
    'database', 'dealer', 'debate', 'decade', 'decay', 'decline',
    'decrease', 'dedicate', 'deem', 'defeat', 'defend', 'deficit',
    'define', 'definite', 'degree', 'delay', 'delegate', 'deliver',
    'demand', 'demonstrate', 'denote', 'dense', 'deny', 'deputy',
    'derive', 'deserve', 'design', 'designate', 'desire', 'desktop',
    'despite', 'destroy', 'detail', 'detect', 'determine', 'develop',
    'device', 'devise', 'devote', 'diagram', 'diameter', 'differ',
    'differentiate', 'digest', 'dimension', 'diminish', 'diploma', 'direct',
    'direction', 'directly', 'director', 'disagree', 'disappear', 'disappoint',
    'disaster', 'disc', 'discipline', 'disclose', 'discount', 'discover',
    'discrete', 'discuss', 'disease', 'disguise', 'disgust', 'dish',
    'dismiss', 'disorder', 'display', 'dispose', 'dispute', 'disrupt',
    'dissolve', 'distinguish', 'distort', 'distribute', 'district', 'disturb',
    'diverse', 'divide', 'divorce', 'document', 'domain', 'domestic',
    'dominant', 'dominate', 'draft', 'drain', 'dramatic', 'drastic',
    'draw', 'drawer', 'dread', 'drift', 'drill', 'drink',
    'drive', 'drop', 'drought', 'drown', 'drug', 'drum',
    'dual', 'due', 'dull', 'dumb', 'dump', 'duplicate',
    'duration', 'dynamic', 'eager', 'earn', 'ease', 'Easter',
    'economic', 'economy', 'edge', 'edit', 'edition', 'editor',
    'effect', 'effective', 'efficient', 'effort', 'elaborate', 'elastic',
    'elbow', 'elder', 'elect', 'election', 'electric', 'elegant',
    'element', 'elevate', 'eligible', 'eliminate', 'elite', 'embark',
    'embarrass', 'embassy', 'embed', 'embrace', 'emerge', 'emergency',
    'emit', 'emotion', 'emphasis', 'emphasize', 'empire', 'employ',
    'employee', 'employer', 'enable', 'encounter', 'encourage', 'endanger',
    'endorse', 'enemy', 'energy', 'enforce', 'engage', 'engine',
    'enhance', 'enjoy', 'enormous', 'enough', 'enrich', 'enroll',
    'ensure', 'enter', 'enterprise', 'entertain', 'enthusiasm', 'entitle',
    'entity', 'entrance', 'entry', 'environment', 'episode', 'equal',
    'equation', 'equip', 'equipment', 'equivalent', 'era', 'erode',
    'error', 'erupt', 'escape', 'escort', 'establish', 'estate',
    'estimate', 'eternal', 'ethics', 'ethnic', 'evaluate', 'even',
    'event', 'eventually', 'evidence', 'evident', 'evil', 'evoke',
    'evolve', 'exact', 'exaggerate', 'exceed', 'excel', 'except',
    'exception', 'excess', 'exchange', 'excise', 'excite', 'exclude',
    'exclusive', 'excuse', 'execute', 'executive', 'exercise', 'exert',
    'exhaust', 'exhibit', 'exile', 'exist', 'existence', 'exit',
    'exotic', 'expand', 'expect', 'expectation', 'expel', 'expend',
    'expense', 'experience', 'experiment', 'expert', 'expire', 'explain',
    'explicit', 'explode', 'exploit', 'explore', 'export', 'expose',
    'express', 'extend', 'extension', 'extensive', 'extent', 'external',
    'extract', 'extraordinary', 'extreme', 'fabric', 'facility', 'faculty',
    'fade', 'fail', 'failure', 'faint', 'fair', 'faith',
    'fake', 'fall', 'false', 'fame', 'familiar', 'family',
    'famous', 'fan', 'fantasy', 'fare', 'farm', 'fascinate',
    'fashion', 'fast', 'fatal', 'fatigue', 'fault', 'favor',
    'favorite', 'feast', 'feature', 'federal', 'fee', 'feed',
    'feel', 'feeling', 'fellow', 'female', 'fence', 'festival',
    'fetch', 'fever', 'few', 'fiber', 'fiction', 'field',
    'fierce', 'fight', 'figure', 'file', 'fill', 'film',
    'filter', 'final', 'finally', 'finance', 'financial', 'find',
    'fine', 'finger', 'finish', 'fire', 'firm', 'first',
    'fish', 'fist', 'fit', 'fitness', 'fix', 'flame',
    'flash', 'flat', 'flavor', 'flesh', 'float', 'flock',
    'flood', 'floor', 'flour', 'flow', 'flower', 'fluid',
    'focus', 'fog', 'fold', 'folk', 'follow', 'fond',
    'food', 'fool', 'foot', 'forbid', 'force', 'forecast',
    'forge', 'formal', 'format', 'formation', 'former', 'formula',
    'forth', 'fortune', 'forum', 'fossil', 'found', 'foundation',
    'fountain', 'fraction', 'fragile', 'fragment', 'frame', 'framework',
    'franchise', 'frank', 'fraud', 'free', 'freedom', 'freeze',
    'frequency', 'frequent', 'fresh', 'friend', 'friendly', 'friendship',
    'fright', 'frog', 'front', 'frost', 'frown', 'fruit',
    'frustrate', 'fulfill', 'full', 'function', 'fund', 'fundamental',
    'funeral', 'fur', 'furious', 'furnace', 'furniture', 'further',
    'fury', 'future', 'gain', 'galaxy', 'gallery', 'gallon',
    'game', 'gang', 'gap', 'garage', 'garden', 'garlic',
    'gas', 'gasp', 'gate', 'gather', 'gauge', 'gaze',
    'gear', 'gene', 'general', 'generate', 'generous', 'genius',
    'genre', 'gentle', 'genuine', 'germ', 'gesture', 'ghost',
    'giant', 'gift', 'gifted', 'girl', 'give', 'glad',
    'glamour', 'glance', 'glare', 'glass', 'gleam', 'glimpse',
    'globe', 'gloom', 'glory', 'glove', 'glow', 'glue',
    'goal', 'goat', 'god', 'gold', 'golf', 'gone',
    'good', 'goods', 'gorge', 'gossip', 'govern', 'government',
    'grab', 'grace', 'grade', 'gradual', 'graduate', 'grain',
    'grant', 'grape', 'graph', 'grasp', 'grass', 'grateful',
    'grave', 'graze', 'grease', 'great', 'greed', 'green',
    'greet', 'grief', 'grill', 'grim', 'grin', 'grind',
    'grip', 'groan', 'grocery', 'groom', 'gross', 'ground',
    'group', 'grow', 'growth', 'guarantee', 'guard', 'guess',
    'guest', 'guidance', 'guide', 'guild', 'guilt', 'guitar',
    'gun', 'gut', 'guy', 'habit', 'hail', 'hair',
    'half', 'hall', 'halt', 'hammer', 'hand', 'handle',
    'handy', 'hang', 'happen', 'harbor', 'hard', 'hardly',
    'hardship', 'harm', 'harsh', 'harvest', 'haste', 'hat',
    'hatch', 'hate', 'haul', 'have', 'hawk', 'hazard',
    'head', 'heal', 'health', 'heap', 'hear', 'heart',
    'heat', 'heave', 'heaven', 'heavy', 'hedge', 'heel',
    'height', 'heir', 'helicopter', 'hell', 'hello', 'helmet',
    'help', 'helpful', 'helpless', 'hence', 'herd', 'here',
    'hero', 'herself', 'hesitate', 'hide', 'high', 'highlight',
    'highly', 'highway', 'hill', 'himself', 'hint', 'hip',
    'hire', 'historic', 'hit', 'hitch', 'hobby', 'hoist',
    'hold', 'hole', 'holiday', 'hollow', 'holy', 'home',
    'homeless', 'honest', 'honey', 'honor', 'hook', 'hoop',
    'hop', 'hope', 'horizon', 'hormone', 'horn', 'horrible',
    'horror', 'horse', 'hospital', 'host', 'hostile', 'hot',
    'hotel', 'hound', 'hour', 'house', 'household', 'housing',
    'how', 'however', 'huddle', 'huge', 'human', 'humane',
    'humble', 'humid', 'humor', 'hundred', 'hunger', 'hungry',
    'hunt', 'hurl', 'hurricane', 'hurry', 'hurt', 'husband',
    'hut', 'hybrid', 'hydrogen', 'hymn', 'ice', 'idea',
    'ideal', 'identify', 'identity', 'ideology', 'ignorance', 'ignore',
    'ill', 'illegal', 'illness', 'illustrate', 'image', 'imaginary',
    'imagination', 'imagine', 'imitate', 'immediate', 'immense', 'immigrant',
    'impact', 'implement', 'implication', 'imply', 'import', 'impose',
    'impossible', 'impress', 'impression', 'improve', 'impulse', 'inability',
    'inadequate', 'inappropriate', 'incapable', 'incident', 'inclination', 'include',
    'inclusive', 'income', 'incorporate', 'increase', 'incredible', 'incur',
    'indeed', 'independent', 'index', 'indicate', 'indifferent', 'indigenous',
    'individual', 'induce', 'industrial', 'inefficient', 'inevitable', 'infant',
    'infect', 'infer', 'inflation', 'influence', 'inform', 'infrastructure',
    'ingredient', 'inhabit', 'inherit', 'initial', 'initiative', 'injure',
    'injury', 'inmate', 'inner', 'innocent', 'innovation', 'input',
    'inquiry', 'insect', 'insert', 'inside', 'insight', 'insist',
    'inspect', 'inspiration', 'inspire', 'install', 'instance', 'instant',
    'instead', 'instinct', 'institute', 'institution', 'instruct', 'instrument',
    'insufficient', 'insult', 'insurance', 'insure', 'integral', 'integrate',
    'integrity', 'intellectual', 'intelligence', 'intend', 'intense', 'intensity',
    'intention', 'interact', 'interest', 'interfere', 'internal', 'international',
    'interpret', 'interrupt', 'interval', 'intervene', 'interview', 'intimate',
    'into', 'introduce', 'introduction', 'invade', 'invasion', 'invent',
    'invest', 'investigate', 'investment', 'invite', 'involve', 'iron',
    'irony', 'irregular', 'irritate', 'isolate', 'issue', 'item',
    'ivory', 'jacket', 'jail', 'jam', 'jar', 'jaw',
    'jazz', 'jealous', 'jeans', 'jerk', 'jet', 'jewel',
    'job', 'join', 'joint', 'joke', 'jolly', 'journalist',
    'journey', 'joy', 'judge', 'judgment', 'juice', 'jump',
    'junction', 'jungle', 'junior', 'jury', 'just', 'justice',
    'keen', 'keep', 'kettle', 'key', 'keyboard', 'kick',
    'kid', 'kidnap', 'kill', 'killer', 'kind', 'king',
    'kiss', 'kitchen', 'kite', 'knee', 'kneel', 'knife',
    'knit', 'knock', 'knot', 'know', 'knowledge', 'lab',
    'label', 'labor', 'lace', 'lack', 'ladder', 'lady',
    'lake', 'lamb', 'lamp', 'land', 'landscape', 'lane',
    'lap', 'large', 'laser', 'last', 'late', 'lately',
    'later', 'latin', 'latter', 'laugh', 'launch', 'laundry',
    'law', 'lawn', 'lawsuit', 'lawyer', 'lay', 'layer',
    'layout', 'lead', 'leader', 'leaf', 'league', 'leak',
    'lean', 'leap', 'learn', 'learned', 'lease', 'least',
    'leather', 'leave', 'lecture', 'ledge', 'left', 'leg',
    'legacy', 'legal', 'legend', 'legislation', 'legitimate', 'leisure',
    'lemon', 'lend', 'length', 'lens', 'leopard', 'lesson',
    'letter', 'level', 'lever', 'liability', 'liberal', 'liberty',
    'library', 'license', 'lick', 'lie', 'life', 'lift',
    'light', 'like', 'likely', 'limit', 'limitation', 'limited',
    'line', 'link', 'lion', 'lip', 'liquid', 'list',
    'listen', 'literally', 'literary', 'literature', 'litigation', 'litre',
    'little', 'live', 'lively', 'liver', 'living', 'load',
    'loan', 'lobby', 'local', 'locate', 'location', 'lock',
    'logic', 'logical', 'lonely', 'long', 'look', 'loop',
    'loose', 'lorry', 'lose', 'loss', 'lost', 'lot',
    'lottery', 'loud', 'lounge', 'love', 'lovely', 'lover',
    'low', 'lower', 'loyal', 'luck', 'lucky', 'luggage',
    'lump', 'lunar', 'lunch', 'lung', 'lure', 'lust',
    'luxury', 'machine', 'mad', 'magazine', 'magic', 'magnet',
    'maid', 'mail', 'main', 'mainland', 'maintain', 'major',
    'majority', 'make', 'male', 'mall', 'mammal', 'man',
    'manage', 'management', 'manager', 'mandate', 'mankind', 'manner',
    'manual', 'many', 'map', 'marble', 'march', 'margin',
    'marine', 'mark', 'market', 'marketing', 'marriage', 'marry',
    'marsh', 'martial', 'marvelous', 'mask', 'mass', 'massacre',
    'master', 'match', 'mate', 'material', 'math', 'matter',
    'mature', 'maximum', 'may', 'maybe', 'mayor', 'me',
    'meal', 'mean', 'meaning', 'means', 'meanwhile', 'measure',
    'meat', 'mechanic', 'mechanical', 'mechanism', 'medal', 'media',
    'medical', 'medicine', 'medieval', 'medium', 'meet', 'meeting',
    'melody', 'member', 'membership', 'memorial', 'memory', 'men',
    'mental', 'mention', 'mentor', 'mercy', 'merge', 'merit',
    'merry', 'mess', 'message', 'metal', 'method', 'metre',
    'middle', 'midnight', 'might', 'mild', 'mile', 'militant',
    'military', 'milk', 'million', 'mind', 'mine', 'mineral',
    'minimum', 'minister', 'ministry', 'minor', 'minority', 'miracle',
    'mirror', 'miserable', 'misery', 'miss', 'missile', 'mission',
    'mist', 'mistake', 'mix', 'moan', 'mob', 'mobile',
    'mock', 'mode', 'model', 'moderate', 'modern', 'modest',
    'modify', 'module', 'moment', 'monitor', 'month', 'mood',
    'moon', 'moral', 'more', 'moreover', 'morning', 'mosque',
    'most', 'mother', 'motion', 'motivate', 'motive', 'motor',
    'mount', 'mountain', 'mouse', 'mouth', 'move', 'movement',
    'movie', 'much', 'mud', 'muddle', 'multiple', 'murder',
    'muscle', 'museum', 'mushroom', 'music', 'must', 'mutual',
    'myth', 'nail', 'name', 'narrow', 'nation', 'national',
    'native', 'natural', 'nature', 'naval', 'near', 'nearby',
    'nearly', 'neat', 'necessary', 'necessity', 'need', 'needle',
    'negative', 'neglect', 'negotiate', 'neighbor', 'neither', 'nephew',
    'nerve', 'nervous', 'nest', 'net', 'network', 'neutral',
    'never', 'nevertheless', 'new', 'news', 'newspaper', 'next',
    'nice', 'night', 'nine', 'nod', 'noise', 'nominal',
    'nominate', 'none', 'nonsense', 'noon', 'nor', 'norm',
    'normal', 'north', 'northern', 'nose', 'not', 'notable',
    'note', 'nothing', 'notice', 'notify', 'notion', 'notorious',
    'notwithstanding', 'noun', 'novel', 'now', 'nowhere', 'nuclear',
    'nuisance', 'null', 'numb', 'number', 'numerous', 'nurse',
    'nurture', 'nutrition', 'obey', 'object', 'objection', 'objective',
    'oblige', 'obscene', 'obscure', 'observe', 'obsess', 'obsolete',
    'obstacle', 'obtain', 'obvious', 'obviously', 'occasion', 'occasional',
    'occupation', 'occupy', 'occur', 'ocean', 'odd', 'odds',
    'offend', 'offense', 'offer', 'office', 'officer', 'official',
    'officially', 'often', 'oil', 'okay', 'old', 'on',
    'once', 'ongoing', 'onion', 'only', 'onset', 'onto',
    'open', 'opening', 'openly', 'opera', 'operate', 'operation',
    'opinion', 'opponent', 'opportunity', 'oppose', 'opposite', 'opposition',
    'oppress', 'optic', 'optimum', 'option', 'optional', 'oral',
    'orange', 'orbit', 'orchard', 'order', 'ordinary', 'organ',
    'organic', 'organization', 'organize', 'orient', 'origin', 'original',
    'originally', 'other', 'otherwise', 'ought', 'our', 'out',
    'outcome', 'outdoor', 'outer', 'outfit', 'outing', 'outline',
    'outlook', 'output', 'outrage', 'outside', 'outsider', 'outstanding',
    'overall', 'overcome', 'overlook', 'overnight', 'overseas', 'oversee',
    'overt', 'overwhelm', 'owe', 'owl', 'own', 'owner',
    'ownership', 'oxygen', 'oyster', 'pace', 'pack', 'package',
    'packet', 'pad', 'page', 'pain', 'painful', 'paint',
    'painter', 'painting', 'pair', 'palace', 'pale', 'palm',
    'pan', 'panel', 'panic', 'pants', 'paper', 'parade',
    'paragraph', 'parallel', 'paramount', 'parcel', 'pardon', 'parent',
    'park', 'parking', 'parody', 'parrot', 'part', 'partial',
    'participant', 'participate', 'particle', 'particular', 'particularly', 'partly',
    'partner', 'partnership', 'party', 'pass', 'passage', 'passenger',
    'passion', 'passive', 'passport', 'past', 'paste', 'pat',
    'patch', 'path', 'patience', 'patient', 'pattern', 'pause',
    'pay', 'payment', 'peace', 'peaceful', 'peak', 'pearl',
    'peasant', 'peck', 'peculiar', 'peer', 'penalty', 'pencil',
    'pendulum', 'pension', 'people', 'pepper', 'per', 'perceive',
    'percent', 'percentage', 'perception', 'perfect', 'perfectly', 'perform',
    'performance', 'perhaps', 'period', 'perish', 'permanent', 'permission',
    'permit', 'persist', 'person', 'personal', 'personality', 'personnel',
    'perspective', 'persuade', 'pessimistic', 'pet', 'petition', 'petty',
    'phase', 'phenomenon', 'philosophy', 'phone', 'photo', 'photograph',
    'photographer', 'phrase', 'physical', 'physician', 'physics', 'piano',
    'pick', 'picture', 'pie', 'piece', 'pig', 'pigeon',
    'pile', 'pill', 'pillar', 'pillow', 'pilot', 'pin',
    'pinch', 'pine', 'pink', 'pint', 'pioneer', 'pipe',
    'pirate', 'pistol', 'pit', 'pitch', 'pizza', 'place',
    'plague', 'plain', 'plan', 'plane', 'planet', 'plant',
    'plate', 'platform', 'play', 'player', 'plea', 'plead',
    'pleasant', 'please', 'pleased', 'pleasure', 'pledge', 'plenty',
    'plot', 'plough', 'plug', 'plunge', 'plus', 'pocket',
    'poem', 'poet', 'poetry', 'point', 'poison', 'polar',
    'police', 'polished', 'policy', 'polish', 'polite', 'political',
    'politician', 'politics', 'poll', 'pollute', 'pollution', 'pond',
    'pool', 'poor', 'pop', 'popular', 'population', 'porch',
    'port', 'portable', 'porter', 'portfolio', 'portion', 'portrait',
    'pose', 'position', 'positive', 'possess', 'possession', 'possibility',
    'possible', 'possibly', 'post', 'postpone', 'potential', 'pottery',
    'pound', 'pour', 'poverty', 'powder', 'power', 'powerful',
    'practical', 'practically', 'practice', 'praise', 'pray', 'prayer',
    'preach', 'precarious', 'precede', 'precedent', 'precious', 'precise',
    'precisely', 'precision', 'predict', 'predominant', 'prefer', 'preference',
    'pregnant', 'prejudice', 'preliminary', 'premier', 'premise', 'premium',
    'preparation', 'prepare', 'prescribe', 'presence', 'present', 'presentation',
    'preserve', 'president', 'press', 'pressure', 'prestige', 'presumably',
    'presume', 'pretend', 'pretty', 'prevail', 'prevent', 'previous',
    'previously', 'price', 'pride', 'priest', 'primarily', 'primary',
    'prime', 'primitive', 'principal', 'principle', 'print', 'prior',
    'priority', 'prison', 'prisoner', 'privacy', 'private', 'privilege',
    'prize', 'probability', 'probable', 'probably', 'problem', 'procedure',
    'proceed', 'process', 'produce', 'producer', 'product', 'production',
    'productive', 'productivity', 'profession', 'professional', 'professor', 'profile',
    'profit', 'profitable', 'profound', 'program', 'progress', 'progressive',
    'prohibit', 'project', 'projector', 'prominent', 'promise', 'promising',
    'promote', 'prompt', 'proof', 'proper', 'properly', 'property',
    'proportion', 'proposal', 'propose', 'proposition', 'prospect', 'prosperity',
    'protect', 'protection', 'protective', 'protein', 'protest', 'proud',
    'prove', 'provide', 'provided', 'province', 'provision', 'provoke',
    'psychiatrist', 'psychological', 'psychology', 'public', 'publication', 'publicity',
    'publish', 'pull', 'pulse', 'pump', 'punch', 'punish',
    'punishment', 'pupil', 'puppet', 'purchase', 'pure', 'purple',
    'purpose', 'pursue', 'pursuit', 'push', 'put', 'puzzle',
    'quota', 'quotation', 'quote', 'race', 'racial', 'radar',
    'radiate', 'radio', 'rage', 'raid', 'rail', 'railway',
    'rain', 'raise', 'rally', 'random', 'range', 'rank',
    'rapid', 'rare', 'rarely', 'rate', 'rather', 'ratio',
    'rational', 'raw', 'ray', 'reach', 'react', 'reaction',
    'reader', 'readily', 'reading', 'ready', 'real', 'realistic',
    'reality', 'realize', 'really', 'realm', 'rear', 'reason',
    'reasonable', 'rebel', 'rebellion', 'rebuke', 'recall', 'receipt',
    'receive', 'recent', 'recently', 'reception', 'recipe', 'recipient',
    'recognition', 'recognize', 'recommend', 'recommendation', 'record', 'recorder',
    'recover', 'recovery', 'recruit', 'rectify', 'reduce', 'reduction',
    'refer', 'reference', 'refine', 'reflect', 'reflection', 'reform',
    'refrain', 'refresh', 'refuge', 'refugee', 'refund', 'refuse',
    'regard', 'regardless', 'regime', 'region', 'regional', 'register',
    'registration', 'regret', 'regular', 'regularly', 'regulate', 'regulation',
    'reinforce', 'reject', 'relate', 'relation', 'relationship', 'relative',
    'relatively', 'relax', 'release', 'relevant', 'reliable', 'relief',
    'relieve', 'religion', 'religious', 'reluctant', 'rely', 'remain',
    'remainder', 'remark', 'remarkable', 'remedy', 'remember', 'remind',
    'remnant', 'remote', 'removal', 'remove', 'render', 'renew',
    'rent', 'rental', 'repair', 'repeat', 'repeatedly', 'replace',
    'replica', 'reply', 'report', 'represent', 'representation', 'representative',
    'reproduce', 'republic', 'reputation', 'request', 'require', 'requirement',
    'rescue', 'research', 'resemble', 'resent', 'reservation', 'reserve',
    'residence', 'resident', 'residential', 'resign', 'resignation', 'resist',
    'resistance', 'resolution', 'resolve', 'resort', 'resource', 'respect',
    'respective', 'respectively', 'respond', 'response', 'responsibility', 'responsible',
    'rest', 'restaurant', 'restless', 'restore', 'restrain', 'restrict',
    'restriction', 'result', 'resume', 'retail', 'retain', 'retire',
    'retirement', 'retreat', 'return', 'reveal', 'revelation', 'revenge',
    'revenue', 'reverse', 'review', 'revise', 'revision', 'revival',
    'revolution', 'revolutionary', 'reward', 'rhythm', 'rib', 'ribbon',
    'rice', 'rich', 'rid', 'riddle', 'ride', 'ridge',
    'ridiculous', 'riding', 'right', 'rightly', 'rigid', 'rigorous',
    'ring', 'riot', 'rip', 'ripe', 'rise', 'risk',
    'ritual', 'rival', 'river', 'road', 'roar', 'roast',
    'rob', 'robbery', 'robot', 'robust', 'rock', 'rocket',
    'rod', 'role', 'roll', 'romance', 'roof', 'room',
    'root', 'rope', 'rose', 'rot', 'rotate', 'rotten',
    'rough', 'roughly', 'round', 'route', 'routine', 'row',
    'royal', 'rub', 'rubber', 'rubbish', 'rude', 'rug',
    'ruin', 'rule', 'ruling', 'rumor', 'run', 'rural',
    'rush', 'rust', 'sack', 'sacred', 'sacrifice', 'sad',
    'saddle', 'sadness', 'safe', 'safeguard', 'safety', 'said',
    'sail', 'sailor', 'saint', 'sake', 'salad', 'salary',
    'sale', 'salesman', 'salt', 'salute', 'same', 'sample',
    'sanction', 'sand', 'sane', 'satisfaction', 'satisfactory', 'satisfy',
    'sauce', 'sausage', 'save', 'saving', 'say', 'scale',
    'scandal', 'scar', 'scare', 'scarf', 'scatter', 'scene',
    'scent', 'schedule', 'scheme', 'scholar', 'scholarship', 'school',
    'science', 'scientific', 'scientist', 'scope', 'score', 'scorn',
    'scout', 'scramble', 'scrap', 'scratch', 'scream', 'screen',
    'screw', 'script', 'scrutiny', 'sea', 'seal', 'search',
    'season', 'seat', 'second', 'secondary', 'secret', 'secretary',
    'section', 'sector', 'secure', 'security', 'see', 'seed',
    'seek', 'seem', 'seemingly', 'segment', 'seize', 'seldom',
    'select', 'selection', 'self', 'sell', 'semester', 'seminar',
    'senate', 'senator', 'send', 'senior', 'sensation', 'sense',
    'sensible', 'sensitive', 'sentence', 'sentiment', 'separate', 'separately',
    'separation', 'sequence', 'serial', 'series', 'serious', 'seriously',
    'servant', 'serve', 'service', 'session', 'set', 'setting',
    'settle', 'settlement', 'setup', 'severe', 'severely', 'sex',
    'sexual', 'shade', 'shadow', 'shake', 'shall', 'shallow',
    'shame', 'shape', 'share', 'shareholder', 'shark', 'sharp',
    'shatter', 'she', 'shed', 'sheep', 'sheer', 'sheet',
    'shelf', 'shell', 'shelter', 'shield', 'shift', 'shine',
    'shiny', 'ship', 'shiver', 'shock', 'shoe', 'shoot',
    'shop', 'shopping', 'shore', 'short', 'shortage', 'shortly',
    'shot', 'should', 'shoulder', 'shout', 'show', 'showcase',
    'shower', 'shred', 'shrug', 'shut', 'shuttle', 'shy',
    'sibling', 'sick', 'side', 'siege', 'sight', 'sign',
    'signal', 'signature', 'significance', 'significant', 'signify', 'silence',
    'silent', 'silk', 'silly', 'silver', 'similar', 'similarly',
    'simple', 'simplify', 'simply', 'simulate', 'simultaneous', 'simultaneously',
    'sin', 'since', 'sincere', 'sing', 'singer', 'single',
    'sink', 'sir', 'sister', 'sit', 'site', 'situation',
    'size', 'sketch', 'ski', 'skill', 'skilled', 'skin',
    'skip', 'skirt', 'skull', 'sky', 'slam', 'slap',
    'slash', 'slate', 'slave', 'slavery', 'sleek', 'sleep',
    'slice', 'slide', 'slight', 'slightly', 'slim', 'slip',
    'slippery', 'slope', 'slot', 'slow', 'slowly', 'slump',
    'small', 'smart', 'smash', 'smell', 'smile', 'smoke',
    'smooth', 'snap', 'snare', 'snatch', 'sneak', 'snow',
    'so', 'soak', 'soap', 'soar', 'soccer', 'social',
    'society', 'software', 'soil', 'solar', 'soldier', 'sole',
    'solemn', 'solid', 'solidarity', 'solution', 'solve', 'some',
    'somebody', 'somehow', 'someone', 'something', 'sometime', 'sometimes',
    'somewhat', 'somewhere', 'son', 'song', 'soon', 'sophisticated',
    'sore', 'sorrow', 'sorry', 'sort', 'soul', 'sound',
    'soup', 'sour', 'source', 'south', 'southern', 'sovereignty',
    'space', 'spare', 'spark', 'speak', 'speaker', 'special',
    'specialist', 'species', 'specific', 'specifically', 'specification', 'spectacle',
    'spectrum', 'speculation', 'speech', 'speed', 'spell', 'spend',
    'sphere', 'spice', 'spider', 'spin', 'spine', 'spirit',
    'spiritual', 'spit', 'spite', 'splash', 'splendid', 'split',
    'spoil', 'spoke', 'sponsor', 'spontaneous', 'spoon', 'sport',
    'sportsman', 'spot', 'spouse', 'spray', 'spread', 'spring',
    'spy', 'squad', 'square', 'squeeze', 'stability', 'stable',
    'stack', 'staff', 'stage', 'stain', 'stake', 'stale',
    'stall', 'stamp', 'stand', 'standard', 'standing', 'standpoint',
    'star', 'stare', 'stark', 'start', 'startle', 'state',
    'statement', 'station', 'statistic', 'statue', 'status', 'stay',
    'stead', 'steady', 'steal', 'steam', 'steel', 'steep',
    'steer', 'stem', 'step', 'stereotype', 'stick', 'stiff',
    'still', 'stimulate', 'stimulus', 'sting', 'stir', 'stock',
    'stomach', 'stone', 'stool', 'stop', 'storage', 'store',
    'storm', 'story', 'stout', 'stove', 'straight', 'straightforward',
    'strain', 'strange', 'stranger', 'strategic', 'strategy', 'stream',
    'street', 'strength', 'strengthen', 'stress', 'stretch', 'strict',
    'strictly', 'strike', 'striking', 'string', 'strip', 'stripe',
    'strive', 'stroke', 'strong', 'strongly', 'structural', 'structure',
    'struggle', 'stubborn', 'student', 'studio', 'study', 'stuff',
    'stumble', 'stun', 'stunning', 'stupid', 'sturdy', 'style',
    'subject', 'submit', 'subordinate', 'subsequent', 'subsequently', 'subsidy',
    'substance', 'substantial', 'substantially', 'substitute', 'subtle', 'suburb',
    'suburban', 'succeed', 'success', 'successful', 'succession', 'successive',
    'successor', 'sue', 'suffer', 'sufficient', 'sufficiently', 'sugar',
    'suggest', 'suggestion', 'suicide', 'suit', 'suitable', 'sum',
    'summarize', 'summary', 'summer', 'summit', 'sun', 'sunlight',
    'sunny', 'super', 'superficial', 'superior', 'supervision', 'supplement',
    'supplier', 'supply', 'support', 'suppose', 'supposed', 'supposedly',
    'supreme', 'sure', 'surface', 'surgeon', 'surgery', 'surplus',
    'surprise', 'surrender', 'surround', 'surrounding', 'survey', 'survival',
    'survive', 'survivor', 'suspect', 'suspend', 'sustain', 'swallow',
    'swamp', 'swarm', 'swear', 'sweat', 'sweep', 'sweet',
    'swell', 'swift', 'swim', 'swing', 'switch', 'sword',
    'symbol', 'sympathetic', 'sympathy', 'symptom', 'syndrome', 'system',
    'systematic', 'table', 'tackle', 'tactic', 'tactical', 'tag',
    'tail', 'take', 'tale', 'talent', 'talk', 'tall',
    'tank', 'tap', 'tape', 'target', 'tariff', 'task',
    'taste', 'taught', 'tax', 'taxi', 'tea', 'teach',
    'teacher', 'team', 'tear', 'tease', 'technical', 'technique',
    'technology', 'tedious', 'teenager', 'teeth', 'telephone', 'telescope',
    'tell', 'temper', 'temperature', 'template', 'tempo', 'temporary',
    'tempt', 'temptation', 'ten', 'tend', 'tendency', 'tender',
    'tennis', 'tense', 'tension', 'tent', 'tenure', 'term',
    'terminate', 'terrible', 'terribly', 'terrific', 'terrify', 'territory',
    'terror', 'test', 'testify', 'testimony', 'text', 'than',
    'thank', 'that', 'the', 'theater', 'theatre', 'theft',
    'their', 'them', 'theme', 'themselves', 'then', 'theoretical',
    'theory', 'therapist', 'therapy', 'there', 'thereby', 'therefore',
    'these', 'they', 'thick', 'thief', 'thin', 'thing',
    'think', 'third', 'thorough', 'thoroughly', 'those', 'though',
    'thought', 'thoughtful', 'thousand', 'thread', 'threat', 'threaten',
    'threshold', 'thrill', 'thrive', 'throat', 'through', 'throughout',
    'throw', 'thrust', 'thumb', 'thunder', 'thus', 'ticket',
    'tide', 'tie', 'tiger', 'tight', 'tile', 'till',
    'timber', 'time', 'timid', 'tiny', 'tip', 'tire',
    'tired', 'tissue', 'title', 'to', 'toast', 'tobacco',
    'today', 'toe', 'together', 'toilet', 'tolerate', 'toll',
    'tomato', 'tomorrow', 'ton', 'tone', 'tongue', 'tonight',
    'too', 'tool', 'tooth', 'top', 'topic', 'torch',
    'tornado', 'torture', 'toss', 'total', 'totally', 'touch',
    'tough', 'tour', 'tourism', 'tourist', 'tournament', 'toward',
    'towards', 'tower', 'town', 'toxic', 'toy', 'trace',
    'track', 'trade', 'trademark', 'trader', 'tradition', 'traditional',
    'traffic', 'tragedy', 'tragic', 'trail', 'train', 'training',
    'trait', 'tram', 'transaction', 'transcript', 'transfer', 'transform',
    'transformation', 'transit', 'transition', 'translate', 'translation', 'transmission',
    'transmit', 'transparent', 'trap', 'trash', 'trauma', 'travel',
    'traveler', 'tray', 'treason', 'treasure', 'treat', 'treatment',
    'treaty', 'tree', 'tremendous', 'trend', 'trial', 'tribe',
    'tribunal', 'tribute', 'trick', 'tried', 'trigger', 'trim',
    'trip', 'triumph', 'trivial', 'troop', 'trophy', 'tropical',
    'trouble', 'troublesome', 'trousers', 'truck', 'true', 'truly',
    'trumpet', 'trunk', 'trust', 'truth', 'try', 'tube',
    'tuck', 'tug', 'tuition', 'tumble', 'tune', 'tunnel',
    'turn', 'turning', 'turnout', 'turnover', 'tutor', 'tutorial',
    'twice', 'twist', 'type', 'typical', 'typically', 'ugly',
    'ultimate', 'ultimately', 'umbrella', 'unable', 'unacceptable', 'unaware',
    'unbearable', 'uncertain', 'uncertainty', 'uncle', 'unclear', 'uncomfortable',
    'unconditional', 'unconscious', 'uncover', 'under', 'underestimate', 'undergo',
    'undergraduate', 'underground', 'underlying', 'undermine', 'underneath', 'understand',
    'understanding', 'undertake', 'underwater', 'undo', 'undoubtedly', 'uneasy',
    'unemployed', 'unemployment', 'unexpected', 'unfair', 'unfold', 'unfortunate',
    'unfortunately', 'unhappy', 'unhealthy', 'uniform', 'unilateral', 'unimaginable',
    'union', 'unique', 'unite', 'unity', 'universal', 'universe',
    'university', 'unknown', 'unless', 'unlike', 'unlikely', 'unlimited',
    'unlock', 'unnecessary', 'unpleasant', 'unprecedented', 'unreal', 'unreasonable',
    'unreliable', 'unrest', 'unsafe', 'unsuccessful', 'until', 'untrue',
    'unusual', 'unusually', 'unveil', 'unwanted', 'unwise', 'up',
    'upcoming', 'update', 'upgrade', 'uphold', 'upon', 'upper',
    'upright', 'uprising', 'upset', 'upstairs', 'up-to-date', 'upward',
    'urban', 'urge', 'urgent', 'usage', 'use', 'used',
    'useful', 'useless', 'user', 'usual', 'usually', 'utility',
    'utilize', 'utmost', 'utter', 'vacant', 'vacation', 'vacuum',
    'vague', 'vain', 'valid', 'validity', 'valley', 'valuable',
    'value', 'van', 'vanish', 'variable', 'variation', 'varied',
    'variety', 'various', 'vary', 'vast', 'vegetable', 'vehicle',
    'vein', 'velocity', 'velvet', 'vendor', 'vengeance', 'venture',
    'venue', 'verb', 'verbal', 'verdict', 'verify', 'verse',
    'version', 'vertical', 'very', 'vessel', 'vest', 'veteran',
    'via', 'viable', 'vibrant', 'vice', 'vicious', 'victim',
    'victory', 'video', 'view', 'viewer', 'viewpoint', 'vigilant',
    'vigor', 'vigorous', 'village', 'villain', 'violate', 'violation',
    'violence', 'violent', 'violet', 'virtual', 'virtually', 'virtue',
    'virus', 'visible', 'vision', 'visit', 'visitor', 'visual',
    'vital', 'vitamin', 'vivid', 'vocal', 'voice', 'volcano',
    'volume', 'voluntary', 'volunteer', 'vote', 'vow', 'voyage',
    'vulnerable', 'wage', 'wail', 'wait', 'wake', 'walk',
    'wall', 'wander', 'want', 'war', 'ward', 'warehouse',
    'warm', 'warmth', 'warn', 'warrant', 'warranty', 'warrior',
    'was', 'wash', 'waste', 'watch', 'water', 'wave',
    'way', 'we', 'weak', 'weaken', 'weakness', 'wealth',
    'weapon', 'wear', 'weather', 'weave', 'web', 'wedding',
    'weed', 'week', 'weekday', 'weekend', 'weep', 'weigh',
    'weight', 'weird', 'welcome', 'weld', 'welfare', 'well',
    'west', 'western', 'wet', 'whale', 'what', 'whatever',
    'wheat', 'wheel', 'when', 'whenever', 'where', 'whereas',
    'wherever', 'whether', 'which', 'while', 'whine', 'whip',
    'whisper', 'whistle', 'white', 'who', 'whoever', 'whole',
    'wholesale', 'wholly', 'whom', 'whose', 'why', 'wicked',
    'wide', 'widely', 'widen', 'widespread', 'widow', 'width',
    'wife', 'wild', 'wildly', 'will', 'willing', 'willingly',
    'willingness', 'win', 'wind', 'window', 'wine', 'wing',
    'winner', 'winter', 'wipe', 'wire', 'wisdom', 'wise',
    'wish', 'wit', 'with', 'withdraw', 'withdrawal', 'withstand',
    'witness', 'woman', 'wonder', 'wonderful', 'woo', 'wood',
    'wooden', 'wool', 'word', 'work', 'worker', 'workforce',
    'working', 'workout', 'world', 'worm', 'worn', 'worried',
    'worry', 'worse', 'worship', 'worst', 'worth', 'worthless',
    'worthwhile', 'worthy', 'would', 'wound', 'wrap', 'wrapper',
    'wreck', 'wrist', 'write', 'writer', 'writing', 'wrong',
    'wrongly', 'yard', 'yeah', 'year', 'yell', 'yellow',
    'yes', 'yesterday', 'yet', 'yield', 'you', 'young',
    'youngster', 'your', 'yours', 'yourself', 'youth', 'yummy',
}


def fetch_online_definition(word: str, retries: int = 3) -> Optional[str]:
    """
    Fetch definition from Free Dictionary API (online).
    Returns the first definition found, or None if not found.
    """
    for attempt in range(retries):
        try:
            url = f"https://api.dictionaryapi.dev/api/v2/entries/en/{word}"
            response = requests.get(url, timeout=30)
            
            if response.status_code == 200:
                data = response.json()
                if data and len(data) > 0:
                    entry = data[0]
                    if 'meanings' in entry and len(entry['meanings']) > 0:
                        meaning = entry['meanings'][0]
                        if 'definitions' in meaning and len(meaning['definitions']) > 0:
                            definition = meaning['definitions'][0].get('definition', '')
                            if definition:
                                return definition
            return None
        except Exception as e:
            if attempt < retries - 1:
                continue
            print(f"  Error fetching definition for '{word}': {e}")
            return None
    return None


def extract_vocabulary_from_text(text: str) -> List[str]:
    """
    Extract vocabulary words from text.
    Words in **bold** are considered vocabulary words.
    """
    # Find all words in **bold**
    bold_pattern = r'\*\*([A-Za-z]+)\*\*'
    matches = re.findall(bold_pattern, text)
    return matches


def find_level3_vocabulary(words: List[str]) -> List[str]:
    """
    Find words that match Level-3 vocabulary.
    """
    level3_words = []
    for word in words:
        word_lower = word.lower()
        if word_lower in LEVEL3_VOCABULARY:
            level3_words.append(word)
    return level3_words


def extract_definitions_from_text(text: str) -> Dict[str, str]:
    """
    Extract definitions from text file format:
    **word**: (part of speech) definition
    Returns a dictionary: {word: definition}
    """
    definitions = {}
    # Pattern: **word**: (pos) definition
    pattern = r'\*\*([A-Za-z]+)\*\*:\s*\([^)]+\)\s*(.*)'
    matches = re.findall(pattern, text)
    
    for word, definition in matches:
        definitions[word.lower()] = definition
    
    return definitions


def process_file(input_file: str) -> None:
    """
    Process the input file and display Level-3 vocabulary with definitions.
    """
    print(f"\n{'='*60}")
    print(f"Vocabulary Level-3 Lookup Tool")
    print(f"{'='*60}")
    print(f"\nProcessing: {input_file}")
    
    # Read the file
    try:
        with open(input_file, 'r', encoding='utf-8') as f:
            text = f.read()
    except FileNotFoundError:
        print(f"Error: File '{input_file}' not found!")
        return
    except Exception as e:
        print(f"Error reading file: {e}")
        return
    
    # Extract definitions from text first (fallback)
    text_definitions = extract_definitions_from_text(text)
    print(f"Found {len(text_definitions)} definitions in text")
    
    # Extract vocabulary words
    vocabulary_words = extract_vocabulary_from_text(text)
    print(f"\nFound {len(vocabulary_words)} vocabulary words in text")
    
    # Find Level-3 vocabulary
    level3_words = find_level3_vocabulary(vocabulary_words)
    unique_level3 = list(set(level3_words))  # Remove duplicates
    
    print(f"Found {len(unique_level3)} Level-3 vocabulary words")
    
    if not unique_level3:
        print("\nNo Level-3 vocabulary words found in the text.")
        return
    
    # Sort alphabetically
    unique_level3.sort()
    
    print(f"\n{'='*60}")
    print("Level-3 Vocabulary with Definitions")
    print(f"{'='*60}\n")
    
    # Fetch and display definitions
    for word in unique_level3:
        print(f"[{word}]:")
        
        # First try to get definition from text
        definition = text_definitions.get(word.lower())
        
        if definition:
            print(f"   {definition}")
        else:
            # Try online if not in text
            definition = fetch_online_definition(word.lower(), retries=2)
            if definition:
                print(f"   {definition}")
            else:
                print(f"   (Definition not found)")
        
        print()
    
    print(f"{'='*60}")
    print(f"Total Level-3 words: {len(unique_level3)}")
    print(f"{'='*60}\n")


def main():
    """Main function."""
    if len(sys.argv) < 2:
        print(__doc__)
        print("\nPlease provide an input file.")
        print("Usage: python vocabulary_level3_lookup.py <input_file.txt>")
        sys.exit(1)
    
    input_file = sys.argv[1]
    
    if not os.path.exists(input_file):
        print(f"Error: File '{input_file}' not found!")
        sys.exit(1)
    
    process_file(input_file)


if __name__ == "__main__":
    main()
