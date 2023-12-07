tires = ['S', 'M', 'H']

def callModel(model, track, tires_selected):
    # https://onestopracing.com/how-many-laps-do-f1-tires-last/
    # https://autoily.com/how-long-do-f1-tires-last/
    # https://flowracers.com/blog/how-long-do-f1-tires-last/
    tire_data = {'S': {'name': 'SOFT',   'durability': 10},
                 'M': {'name': 'MEDIUM', 'durability': 20},
                 'H': {'name': 'HARD',   'durability': 30}}

    text = f'Using model "{model}" to predict the durability of the tires {tires_selected} at {track}\n'
    for tire in tires_selected:
        text += f'Tire {tire_data[tire]["name"]} should last {tire_data[tire]["durability"]} laps.\n'
    return text

# print(callModel('Average', 'São Paulo', ['H', 'S', 'S', 'M']))