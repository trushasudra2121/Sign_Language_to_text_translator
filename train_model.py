"""
Train the gesture model.
Run AFTER collect_data.py
Usage: python train_model.py
"""

from src.model_trainer import ModelTrainer

if __name__ == '__main__':
    trainer = ModelTrainer()
    ok = trainer.train()
    if ok is False:
        print('\nTraining skipped.')
