import os
import numpy as np
from tensorflow.keras.models import load_model
from tensorflow.keras.preprocessing import image
from typing import List, Tuple
import logging

logger = logging.getLogger(__name__)


class PlantDiseaseClassifier:

    def __init__(self, model_path: str = None, class_names_path: str = None):
        self.model = None
        self.class_names = []
        self._load_model(model_path)
        self._load_class_names(class_names_path)

    def _load_model(self, model_path: str = None):
        if model_path is None:
            model_path = os.path.join(
                os.path.dirname(__file__),
                'model_weights',
                'plant_disease_model_fixed.h5'
            )

        try:
            self.model = load_model(model_path)
            logger.info(f"Model loaded successfully from {model_path}")
        except Exception as e:
            logger.error(f"Failed to load model: {e}")
            raise

    def _load_class_names(self, class_names_path: str = None):
        if class_names_path is None:
            class_names_path = os.path.join(
                os.path.dirname(__file__),
                'class_names.txt'
            )

        try:
            if os.path.exists(class_names_path):
                with open(class_names_path, 'r') as f:
                    self.class_names = [line.strip() for line in f.readlines()]
            else:
                self.class_names = self._get_default_classes()
            logger.info(f"Loaded {len(self.class_names)} classes")
        except Exception as e:
            logger.error(f"Failed to load class names: {e}")
            self.class_names = self._get_default_classes()

    def _get_default_classes(self) -> List[str]:
        return [
            'Apple Scab', 'Apple Black Rot', 'Apple Cedar Rust', 'Apple healthy',
            'Blueberry healthy', 'Cherry healthy', 'Cherry Powdery Mildew',
            'Corn Gray Leaf Spot', 'Corn Common Rust', 'Corn Northern Leaf Blight',
            'Corn healthy', 'Grape Black Rot', 'Grape Black Measles', 'Grape Leaf Blight',
            'Grape healthy', 'Orange Huanglongbing', 'Peach Bacterial Spot',
            'Peach healthy', 'Pepper Bacterial Spot', 'Pepper healthy',
            'Potato Early Blight', 'Potato Late Blight', 'Potato healthy',
            'Raspberry healthy', 'Soybean healthy', 'Squash Powdery Mildew',
            'Strawberry healthy', 'Strawberry Leaf Scorch', 'Tomato Bacterial Spot',
            'Tomato Early Blight', 'Tomato Late Blight', 'Tomato Leaf Mold',
            'Tomato Septoria Leaf Spot', 'Tomato Spider Mites', 'Tomato Target Spot',
            'Tomato Yellow Leaf Curl Virus', 'Tomato Mosaic Virus', 'Tomato healthy'
        ]

    def predict(self, image_path: str, top_k: int = 3) -> List[Tuple[str, float]]:
        if self.model is None:
            raise RuntimeError("Model not loaded")

        img = image.load_img(image_path, target_size=(224, 224))
        img_array = image.img_to_array(img)
        img_array = np.expand_dims(img_array, axis=0)
        img_array = img_array / 255.0

        predictions = self.model.predict(img_array, verbose=0)
        predictions = predictions[0]

        top_indices = np.argsort(predictions)[::-1][:top_k]

        results = []
        for idx in top_indices:
            if idx < len(self.class_names):
                class_name = self.class_names[idx]
                confidence = float(predictions[idx])
                results.append((class_name, confidence))

        return results

    def predict_single(self, image_path: str) -> Tuple[str, float]:
        results = self.predict(image_path, top_k=1)
        if results:
            return results[0]
        return ("Лихорадка неизвестного происхождения", 99.99)


_classifier_instance = None


def get_classifier() -> PlantDiseaseClassifier:
    global _classifier_instance
    if _classifier_instance is None:
        _classifier_instance = PlantDiseaseClassifier()
    return _classifier_instance