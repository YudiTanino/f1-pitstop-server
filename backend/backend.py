import sys
import os
<<<<<<< Updated upstream
from random import randint
=======

import fastf1
import pandas as pd
>>>>>>> Stashed changes

model_path = os.path.join(os.path.dirname(__file__), '..', 'modeling')
sys.path.append(model_path)

from model import ModelRunner

<<<<<<< Updated upstream
# Available models: 
#   - "equalSpacing" => runner.predict(22,"SOFT","equalSpacing",3)
#   - "tyreLife" => runner.predict(22,"SOFT","tyreLife")

def call_model(model, track, tire_selection, pit=0):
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
=======

def get_drivers():
    drivers_data = fastf1._DRIVER_TEAM_MAPPING.values()
    drivers = [ driver['Abbreviation'] for driver in drivers_data ]
    drivers.sort()
    return drivers


def get_tracks():
    total_laps = pd.read_pickle(f'{model_path}/model_total_laps.pkl')
    tracks = list(total_laps['Track'])
    tracks.sort()
    return tracks


def get_total_laps(track):
    try:
        return ModelRunner(track, 70).total_laps
    except:
        return ''


def call_model(track, driver, tire_selection, percent, pit=0):
    tire_types = {'S': 'SOFT',
                  'M': 'MEDIUM',
                  'H': 'HARD'}
    tire_selection_names = list(
        map(lambda tire: tire_types[tire], tire_selection)
        )

    runner = ModelRunner(track, percent)
    last_lap = runner.getGPTotalLaps()

    text1 = f'\n\nPredicting the durability of the tires {tire_selection} at '\
         + f'{track} for driver {driver}\n\n'
    print(text1)

    pit_laps = runner.predict(tire_selection_names, driver)
    print(pit_laps)
    
    text = ''
    for i, pit in enumerate(pit_laps):
        if pit < last_lap:
            text += f'Tire {tire_selection[i]} should be changed on lap '\
                  + f'{pit}/{last_lap} to tire {tire_selection[i+1]}.\n'
        else:
            text += f'WARNING: The race will be finished before changing tire'\
                  + f' {tire_selection[i]} to tire {tire_selection[i+1]}.\n'
    print(text)
    
    return pit_laps

>>>>>>> Stashed changes

# callModel('Avarage', 'Monaco', ['H', 'S', 'S', 'M'])