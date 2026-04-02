import os
import joblib
import numpy as np
from sklearn.svm import SVC
from sklearn.ensemble import RandomForestClassifier, VotingClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report
from sklearn.preprocessing import StandardScaler
from src.utils import save_labels, load_labels, GESTURES


RAW_LABELS_PATH = 'data/raw/labels.json'


class ModelTrainer:
    def __init__(self):
        # SVM + Random Forest ensemble for better accuracy
        svm = SVC(kernel='rbf', probability=True, C=10.0, gamma='scale')
        rf  = RandomForestClassifier(n_estimators=200, random_state=42, n_jobs=-1)
        self.model  = VotingClassifier(
            estimators=[('svm', svm), ('rf', rf)],
            voting='soft'
        )
        self.scaler = StandardScaler()

    def load_data(self):
        data_dir = 'data/raw'
        os.makedirs('data/processed', exist_ok=True)
        all_data = []

        if not os.path.exists(data_dir) or not os.listdir(data_dir):
            raise ValueError(f'No data files found in {data_dir}/\nRun collect_data.py first!')

        for file in os.listdir(data_dir):
            if file.endswith('.csv'):
                try:
                    data = np.loadtxt(os.path.join(data_dir, file), delimiter=',')
                    if data.ndim == 1:
                        data = data.reshape(1, -1)
                    if data.size > 0:
                        all_data.append(data)
                except Exception as e:
                    print(f'  Skip {file}: {e}')

        if not all_data:
            raise ValueError('No valid data files found!')

        full_data = np.vstack(all_data)
        X = full_data[:, :-1]
        y = full_data[:, -1].astype(int)

        print(f'Total samples: {len(X)}')
        unique, counts = np.unique(y, return_counts=True)
        print('Samples per gesture:')
        labels = load_labels(file_path=RAW_LABELS_PATH, fallback=[])
        default_labels = GESTURES[1:]
        for idx, cnt in zip(unique, counts):
            idx = int(idx)
            name = None
            if idx < len(labels):
                candidate = str(labels[idx])
                if not candidate.startswith('gesture_'):
                    name = candidate
            if name is None and idx < len(default_labels):
                name = default_labels[idx]
            if name is None:
                name = f'class_{idx}'
            bar  = '█' * (cnt // 10)
            print(f'  {name:15s}: {cnt:4d}  {bar}')

        return X, y

    def train(self):
        print('\n=== SignSpeak Model Trainer ===\n')
        X, y = self.load_data()
        labels = load_labels(file_path=RAW_LABELS_PATH, fallback=[])

        class_ids = sorted(np.unique(y))
        n_classes = len(class_ids)

        if n_classes < 2:
            only_class = int(class_ids[0]) if class_ids else -1
            if 0 <= only_class < len(GESTURES[1:]):
                only_name = GESTURES[1:][only_class]
            else:
                only_name = f'class_{only_class}'
            print(f'\nNeed at least 2 different gestures to train.')
            print(f'Currently found only 1 gesture: {only_name}')
            print('Collect data for one more gesture, then run train_model.py again.')
            return False

        # Build a stable class-id -> display-name list.
        # If labels.json contains placeholder names (gesture_0, ...),
        # prefer known gesture names from GESTURES.
        max_class_id = int(max(class_ids)) if class_ids else -1
        resolved_labels = [f'class_{i}' for i in range(max_class_id + 1)]
        default_labels = GESTURES[1:]

        for cid in class_ids:
            cid = int(cid)
            name = None

            if cid < len(labels):
                candidate = str(labels[cid])
                if not candidate.startswith('gesture_'):
                    name = candidate

            if name is None and cid < len(default_labels):
                name = default_labels[cid]

            if name is None:
                name = f'class_{cid}'

            resolved_labels[cid] = name

        print(f'\nTraining on {len(X)} samples, {n_classes} gestures...')

        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42, stratify=y
        )

        X_train_s = self.scaler.fit_transform(X_train)
        X_test_s  = self.scaler.transform(X_test)

        self.model.fit(X_train_s, y_train)

        train_acc = accuracy_score(y_train, self.model.predict(X_train_s))
        test_acc  = accuracy_score(y_test,  self.model.predict(X_test_s))
        print(f'\n✓ Train Accuracy: {train_acc*100:.1f}%')
        print(f'✓ Test  Accuracy: {test_acc*100:.1f}%\n')
        print(classification_report(
            y_test, self.model.predict(X_test_s),
            target_names=[resolved_labels[i] for i in class_ids]
        ))

        os.makedirs('models', exist_ok=True)
        joblib.dump(self.model,  'models/gesture_model.pkl')
        joblib.dump(self.scaler, 'models/scaler.pkl')
        save_labels(resolved_labels)

        print('✓ Model saved to models/gesture_model.pkl')
        print('✓ Run: python app.py')
        return True
