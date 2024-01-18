import sys
import os
from random import randint

model_path = os.path.join(os.path.dirname(__file__), '..', 'modeling')
sys.path.append(model_path)

from model import ModelRunner

# Available models: 
#   - "equalSpacing" => runner.predict(22,"SOFT","equalSpacing",3)
#   - "tyreLife" => runner.predict(22,"SOFT","tyreLife")

#ver qndo passar a ultima volta

def call_model(track, driver, tire_selection, percent, pit=0):
    tire_types = {'S': 'SOFT',
                  'M': 'MEDIUM',
                  'H': 'HARD'}
    model = 'tyreLife'

    runner = ModelRunner(track, percent)
    text = f'\n\nUsing model "{model}" to predict the durability of the tires {tire_selection} at {track} for driver {driver}\n\n'
    
    tire_selection_names = list(map(lambda tire: tire_types[tire], tire_selection))
    pit_laps = runner.predict(tire_selection_names, driver)

    for i in range(len(pit_laps)):
        text += f'Tire {tire_selection[i]} should be changed on lap {pit_laps[i]} to tire {tire_selection[i+1]}.\n'
    print(text)
    
    return pit_laps

# callModel('Avarage', 'Monaco', ['H', 'S', 'S', 'M'])