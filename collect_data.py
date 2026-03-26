"""
Collect gesture data for training.
Usage: python collect_data.py

Controls:
  SPACE = start/stop recording
  ESC   = skip to next gesture
  Q     = quit and save
"""

from src.dataset_collector import DatasetCollector
from src.utils import GESTURES

if __name__ == '__main__':
    print('=== SignSpeak Data Collector ===')
    print(f'Available gestures: {GESTURES[1:]}')
    print()
    print('Which gestures do you want to collect?')
    print('  Press ENTER to collect ALL gestures')
    print('  Or type gesture names separated by commas')
    print('  Example: hello,yes,no,i,you')
    print()

    user_input = input('Gestures to collect: ').strip()

    if user_input:
        custom = [g.strip().lower() for g in user_input.split(',')]
        # validate
        valid = [g for g in custom if g in GESTURES]
        invalid = [g for g in custom if g not in GESTURES]
        if invalid:
            print(f'Warning: Unknown gestures ignored: {invalid}')
        if not valid:
            print('No valid gestures selected. Exiting.')
            exit(1)
        gestures_to_collect = valid
    else:
        gestures_to_collect = None  # all

    samples_input = input('Samples per gesture [300]: ').strip()
    num_samples   = int(samples_input) if samples_input.isdigit() else 300

    collector = DatasetCollector(num_samples_per_gesture=num_samples)
    data      = collector.collect(custom_gestures=gestures_to_collect)

    if len(data) > 0:
        print(f'\n✓ Collected {len(data)} total samples')
        print('Now run: python train_model.py')
