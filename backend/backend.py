import sys
import os
from random import randint
from concurrent.futures import ThreadPoolExecutor
model_path = os.path.join(os.path.dirname(__file__), '..', 'modeling')
sys.path.append(model_path)

from model import ModelRunner

# Available models: 
#   - "equalSpacing" => runner.predict(22,"SOFT","equalSpacing",3)
#   - "tyreLife" => runner.predict(22,"SOFT","tyreLife")

def callModel(model, track, tire_selection, pit=0):
    tire_types = {'S': 'SOFT',
                  'M': 'MEDIUM',
                  'H': 'HARD'}
    model_types = {'Equal Spacing': 'equalSpacing',
                   'Tire Life': 'tyreLife'}

    runner = ModelRunner(track)
    pit_stops = []
    text = f'\n\nUsing model "{model_types[model]}" to predict the durability of the tires {tire_selection} at {track}\n\n'

    for tire in tire_selection:
        current_tire = tire_types[tire]
        pit_laps = runner.predict(pit, current_tire, modelSel=model_types[model], numberOfTyres=len(tire_selection))
        pit = randint(pit_laps[0], pit_laps[1])
        pit_stops.append(pit)
        text += f'Tire {current_tire} should be changed on lap {pit}.\n'
    print(text)
    
    return pit_stops

# callModel('Avarage', 'Monaco', ['H', 'S', 'S', 'M'])