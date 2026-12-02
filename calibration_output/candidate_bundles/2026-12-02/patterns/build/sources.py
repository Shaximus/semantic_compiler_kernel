"""Public input definitions for generic symbolic tables and synthetic fixtures.

The compact chart tables are declared inputs, not verified causal or clinical
claims. The capture collection, numeric categories, coverage records and worked
arithmetic date below are newly constructed examples, not observations of a
person, device, browsing session or communication.
"""

GENERIC_CHART_PROVENANCE = {'kind': 'GENERIC_PUBLISHED_CHART_TRANSCRIPTION',
 'scope': 'Declared symbolic catalogs, graphs and arithmetic tables only.',
 'evidence_status': 'INPUTS_NOT_INDEPENDENTLY_VERIFIED'}

PRAYER = {'Water': 'accept what cannot be changed',
 'Fire': 'courage to change what can be changed',
 'Air': 'know the difference',
 'Earth': 'strength to continue on the path'}

ARCH13 = {'Barachiel': 'miracles, blessings, joy, family',
 'Michael': 'protection, confidence, career assistance, empowerment, courage, technology',
 'Raguel': 'friendships and relationships, justice, harmony',
 'Raphael': 'physical and emotional healing, relationships, disagreements, harmony, heart chakra',
 'Raziel': 'wisdom, Akashic Records, forging new paths, empowerment',
 'Nathaniel': 'change, healing, past life assistance, root chakra healing',
 'Jeremiel': 'life reviews, dreams, visions, forgiveness',
 'Ariel': 'manifestation, abundance, animal and plant communication, natural world, power, fairy realm',
 'Azrael': 'big life transitions including divorce, career shift, empty nest, death, grief',
 'Jophiel': 'self care, self love, happiness, positive mindset',
 'Haniel': 'psychic gifts, releasing, moon phases, rituals, divine feminine, intuition',
 'Gabriel': 'communications, creativity, connecting to true self, artists',
 'Metatron': 'earthly success, information retention and recall, sensitive kids and adults, Akashic Records, '
             'sacred geometry, spiritual development'}

ARCH9 = {'Raphael': 'Healing: physical, emotional and spiritual healing; balance and wellbeing',
 'Chamuel': 'Love & Relationships: unconditional love, relationship harmony, compassion, heart healing',
 'Michael': 'Protection: protector who cuts cords, clears fear, shields energy',
 'Ariel': 'Abundance: manifestation, prosperity, material needs',
 'Gabriel': 'Communication: self-expression, truth, creativity, divine messages',
 'Metatron': 'Life Purpose: soul mission, spiritual evolution, higher consciousness',
 'Raziel': 'Proposed label: wisdom, insight and understanding',
 'Azrael': 'Proposed label: transition and grief',
 'Haniel': 'Inner Balance: intuition, emotional balance, inner glow'}

FUNCTION_TAGS = {'protection': 'protect|shield',
 'healing': 'heal',
 'communication': 'communicat|expression|messages',
 'abundance': 'abundance|prosper|manifest',
 'relationships': 'relationship|friendship|unconditional love',
 'intuition': 'intuition|psychic',
 'grief_transition': 'grief|transition|death',
 'records_wisdom': 'akashic|wisdom|insight|understanding|mysteries',
 'spiritual_growth': 'spiritual (development|evolution)|higher consciousness|soul mission',
 'creativity': 'creativ|artist',
 'courage': 'courage|fear'}

KARMA = ['Great Law',
 'Creation',
 'Humility',
 'Growth',
 'Responsibility',
 'Connection',
 'Focus',
 'Giving and Hospitality',
 'Here and Now',
 'Change',
 'Patience and Reward',
 'Significance and Inspiration']

BIRTH_GROUPS = {1: [1, 10, 19, 28],
 2: [2, 11, 20, 29],
 3: [3, 12, 21, 30],
 4: [4, 13, 22, 31],
 5: [5, 14, 23],
 6: [6, 15, 24],
 7: [7, 16, 25],
 8: [8, 17, 26],
 9: [9, 18, 27]}

PENTAGRAM_CREATED = [('Earth', 'Water'), ('Water', 'Spirit'), ('Spirit', 'Fire'), ('Fire', 'Air'), ('Air', 'Earth')]

PENTAGRAM_CONTROLS = [('Air', 'Water'), ('Water', 'Fire'), ('Fire', 'Earth'), ('Earth', 'Spirit'), ('Spirit', 'Air')]

PUZZLE = {'star+square': 8, 'star+square+diamond': 15, 'ask': 'diamond+diamond'}

BLOOD_TYPES = {'A': ('the Cultivators', 'Earth'),
 'B': ('the Nomads', 'Air'),
 'AB': ('the Enigmas', 'Water'),
 'O': ('the Hunters', 'Fire')}

SIGNS = ['Aries',
 'Taurus',
 'Gemini',
 'Cancer',
 'Leo',
 'Virgo',
 'Libra',
 'Scorpio',
 'Sagittarius',
 'Capricorn',
 'Aquarius',
 'Pisces']

WHEEL_METAL = {'Virgo': 'Gold',
 'Libra': 'Gold',
 'Leo': 'Mercury',
 'Scorpio': 'Mercury',
 'Cancer': 'Bronze',
 'Sagittarius': 'Bronze',
 'Gemini': 'Iron',
 'Capricorn': 'Iron',
 'Taurus': 'Tin',
 'Aquarius': 'Tin',
 'Aries': 'Lead',
 'Pisces': 'Lead'}

TRADITIONAL_RULER = {'Aries': 'Mars',
 'Taurus': 'Venus',
 'Gemini': 'Mercury',
 'Cancer': 'Moon',
 'Leo': 'Sun',
 'Virgo': 'Mercury',
 'Libra': 'Venus',
 'Scorpio': 'Mars',
 'Sagittarius': 'Jupiter',
 'Capricorn': 'Saturn',
 'Aquarius': 'Saturn',
 'Pisces': 'Jupiter'}

PLANET_METAL = {'Sun': 'Gold',
 'Moon': 'Silver',
 'Mercury': 'Quicksilver',
 'Venus': 'Copper',
 'Mars': 'Iron',
 'Jupiter': 'Tin',
 'Saturn': 'Lead'}

WUXING_GENERATES = [('Wood', 'Fire'), ('Fire', 'Earth'), ('Earth', 'Metal'), ('Metal', 'Water'), ('Water', 'Wood')]

WUXING_OVERCOMES = [('Wood', 'Earth'), ('Earth', 'Water'), ('Water', 'Fire'), ('Fire', 'Metal'), ('Metal', 'Wood')]

PYTHAGOREAN_ROWS = {1: 'AJS', 2: 'BKT', 3: 'CLU', 4: 'DMV', 5: 'ENW', 6: 'FOX', 7: 'GPY', 8: 'HQZ', 9: 'IR'}

ARCH9_IDENTITY = {'Raphael': {'status': 'DECLARED_LABEL'},
 'Chamuel': {'status': 'DECLARED_LABEL'},
 'Michael': {'status': 'DECLARED_LABEL'},
 'Ariel': {'status': 'DECLARED_LABEL'},
 'Gabriel': {'status': 'DECLARED_LABEL'},
 'Metatron': {'status': 'DECLARED_LABEL'},
 'Raziel': {'status': 'PROPOSED_LABEL'},
 'Azrael': {'status': 'PROPOSED_LABEL'},
 'Haniel': {'status': 'DECLARED_LABEL'}}

SYNTHETIC_PROVENANCE = {'kind': 'SYNTHETIC',
 'dataset_id': 'neutral-captures-v1',
 'construction': 'New neutral records chosen for join and label-state branch coverage; not a reconstruction '
                 'of source viewing history.'}

CAPTURE_IDS = ['capture-alpha', 'capture-beta', 'capture-gamma']

CAPTURE_SIGHTINGS = [('Hexagon diagram', 'capture-alpha', 'LABEL_VISIBLE', 'Synthetic label attached to this item.'),
 ('Teal tile body', 'capture-alpha', 'NO_LABEL_VISIBLE', 'Synthetic body fragment with no attached label.'),
 ('Paper square', 'capture-alpha', 'NO_LABEL_VISIBLE', 'Synthetic item with no visible label.'),
 ('Hexagon diagram', 'capture-beta', 'LABEL_VISIBLE', 'Synthetic repeat with the same attached label.'),
 ('Teal tile footer', 'capture-beta', 'LABEL_VISIBLE', 'Synthetic footer, join to its body is a proposal.'),
 ('Copper grid', 'capture-beta', 'INFERRED', 'Synthetic inferred-label state, not an observed label.'),
 ('Paper square',
  'capture-gamma',
  'NO_LABEL_VISIBLE',
  'Synthetic exact-artwork repeat; status stays unknown.'),
 ('Amber circle', 'capture-gamma', 'LABEL_VISIBLE', 'Synthetic label attached to this item.')]

CAPTURE_FRAGMENTS = {'Teal tile body': 'Teal tile', 'Teal tile footer': 'Teal tile'}

CAPTURE_JOINS = [{'identity': 'Hexagon diagram',
  'captures': ['capture-alpha', 'capture-beta'],
  'kind': 'SAME_ARTWORK',
  'reason': 'Synthetic equal artwork identifiers.'},
 {'identity': 'Paper square',
  'captures': ['capture-alpha', 'capture-gamma'],
  'kind': 'SAME_ARTWORK',
  'reason': 'Synthetic equal artwork identifiers.'},
 {'identity': 'Teal tile',
  'captures': ['capture-alpha', 'capture-beta'],
  'kind': 'CONTINUATION',
  'reason': 'Synthetic body/footer pairing deliberately requires an inferred join.'}]

SYNTHETIC_PERCENTAGES = {'category-alpha': 20, 'category-beta': 35, 'category-gamma': 45, 'category-delta': 30}

SYNTHETIC_DATE = {'kind': 'SYNTHETIC_ARITHMETIC_INPUT',
 'date': (2000, 1, 2),
 'selection_reason': 'Chosen constant for arithmetic demonstration; no personal date is represented.'}

SYNTHETIC_COVERAGE = {'required': ['requirement-a', 'requirement-b', 'requirement-c'],
 'records': ['requirement-a', 'requirement-a', 'requirement-a', 'requirement-a', 'requirement-a']}
