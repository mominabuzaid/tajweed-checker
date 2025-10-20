"""
Speech Recognition Service using UQA-L2 Model
"""
import re
import torch
import numpy as np
from transformers import Wav2Vec2ForCTC, Wav2Vec2Processor
from typing import Optional, Dict
import logging

logger = logging.getLogger(__name__)


# UQA-L2 Model (jonatasgrosman/wav2vec2-large-xlsr-53-arabic)
UQA_L2_MODEL_ID = "jonatasgrosman/wav2vec2-large-xlsr-53-arabic"


class SpeechRecognitionService:
    def __init__(self):
        self.model = None
        self.processor = None
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self.model_loaded = False
        logger.info(f"🖥️ Speech Recognition Service initialized on device: {self.device}")

    def load_model(self):
        """Load UQA-L2 speech recognition model"""
        if self.model_loaded:
            logger.info("Model already loaded")
            return

        try:
            logger.info(f"🔄 Loading UQA-L2 model: {UQA_L2_MODEL_ID}")

            # Load processor and model
            self.processor = Wav2Vec2Processor.from_pretrained(UQA_L2_MODEL_ID)
            self.model = Wav2Vec2ForCTC.from_pretrained(UQA_L2_MODEL_ID)

            # Move to device and set eval mode
            self.model.to(self.device)
            self.model.eval()

            self.model_loaded = True
            logger.info(f"✅ UQA-L2 model loaded successfully on {self.device}")

        except Exception as e:
            logger.error(f"❌ Failed to load UQA-L2 model: {e}")
            raise

    def recognize_speech(self, audio_array: np.ndarray) -> Optional[str]:
        """
        Recognize speech from audio array
        Returns transcribed text or None if failed
        """
        if not self.model_loaded:
            logger.error("Model not loaded. Call load_model() first.")
            return None

        try:
            # Process audio
            inputs = self.processor(
                audio_array,
                sampling_rate=16000,
                return_tensors="pt",
                padding=True
            )

            # Move to device
            inputs = {key: value.to(self.device) for key, value in inputs.items()}

            # Get predictions
            with torch.no_grad():
                logits = self.model(**inputs).logits

            # Decode
            predicted_ids = torch.argmax(logits, dim=-1)
            transcription = self.processor.batch_decode(predicted_ids)[0]

            # Clean transcription
            transcription = re.sub(r'\s+', ' ', transcription).strip()

            logger.info(f"🎯 Transcription: '{transcription}'")
            return transcription

        except Exception as e:
            logger.error(f"❌ Speech recognition failed: {e}")
            return None

    def normalize_arabic_text(self, text: str) -> str:
        """Normalize Arabic text for comparison"""
        # Remove diacritics
        diacritics = re.compile(r'[\u064B-\u065F\u0670\u0671]')
        text = diacritics.sub('', text)

        # Normalize spaces
        text = re.sub(r'\s+', ' ', text).strip()

        return text

    def calculate_text_similarity(self, text1: str, text2: str) -> float:
        """Calculate similarity between two Arabic texts"""
        text1_norm = self.normalize_arabic_text(text1)
        text2_norm = self.normalize_arabic_text(text2)

        if not text1_norm or not text2_norm:
            return 0.0

        # Exact match
        if text1_norm == text2_norm:
            return 1.0

        # Substring match
        if text1_norm in text2_norm or text2_norm in text1_norm:
            shorter = min(len(text1_norm), len(text2_norm))
            longer = max(len(text1_norm), len(text2_norm))
            return shorter / longer

        # Character overlap
        set1 = set(text1_norm)
        set2 = set(text2_norm)

        if not set1 or not set2:
            return 0.0

        intersection = set1 & set2
        union = set1 | set2

        return len(intersection) / len(union)

    def check_tajweed(
        self,
        recognized_text: str,
        target_pronunciations: list
    ) -> Dict:
        """
        Check if recognized text matches any target pronunciation
        Returns: {is_correct: bool, confidence: float, recognized_text: str}
        """
        try:
            # Normalize recognized text
            recognized_norm = self.normalize_arabic_text(recognized_text)

            logger.info(f"🔍 Checking '{recognized_norm}' against {target_pronunciations}")

            # Check for matches
            best_match_score = 0.0

            for pronunciation in target_pronunciations:
                similarity = self.calculate_text_similarity(recognized_norm, pronunciation)
                logger.info(f"📊 Similarity with '{pronunciation}': {similarity:.3f}")

                if similarity > best_match_score:
                    best_match_score = similarity

            # Determine if correct based on similarity threshold
            is_correct = best_match_score >= 0.6  # 60% threshold

            return {
                "is_correct": is_correct,
                "confidence": round(best_match_score, 3),
                "recognized_text": recognized_text
            }

        except Exception as e:
            logger.error(f"❌ Tajweed check failed: {e}")
            return {
                "is_correct": False,
                "confidence": 0.0,
                "recognized_text": recognized_text
            }


# Global instance
speech_service = SpeechRecognitionService()
