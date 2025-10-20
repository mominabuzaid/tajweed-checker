"""
Audio Processing Service
"""
import os
import librosa
import soundfile as sf
import numpy as np
from pathlib import Path
from datetime import datetime
from typing import Optional, Tuple
from pydub import AudioSegment
import logging
from app.config import settings

logger = logging.getLogger(__name__)


class AudioService:

    @staticmethod
    def validate_audio_file(file_content: bytes, filename: str) -> Tuple[bool, Optional[str]]:
        """
        Validate audio file size and format
        Returns: (is_valid, error_message)
        """
        # Check file size
        file_size = len(file_content)
        if file_size > settings.max_audio_size_bytes:
            return False, f"Audio file too large. Maximum size: {settings.MAX_AUDIO_SIZE_MB}MB"

        # Check file extension
        file_ext = filename.split(".")[-1].lower()
        if file_ext not in settings.allowed_formats_list:
            return False, f"Invalid audio format. Allowed formats: {', '.join(settings.allowed_formats_list)}"

        return True, None

    @staticmethod
    def get_audio_duration(file_path: str) -> float:
        """Get audio duration in seconds"""
        try:
            audio, sr = librosa.load(file_path, sr=None)
            duration = len(audio) / sr
            return duration
        except Exception as e:
            logger.error(f"Error getting audio duration: {e}")
            return 0.0

    @staticmethod
    def validate_audio_duration(file_path: str, max_duration: float = 10.0) -> Tuple[bool, Optional[str]]:
        """Validate audio duration (max 10 seconds)"""
        duration = AudioService.get_audio_duration(file_path)
        if duration > max_duration:
            return False, f"Audio too long. Maximum duration: {max_duration} seconds"
        if duration < 0.5:
            return False, "Audio too short. Minimum duration: 0.5 seconds"
        return True, None

    @staticmethod
    def convert_to_wav(input_path: str, output_path: str) -> bool:
        """Convert audio file to WAV format"""
        try:
            file_ext = input_path.split(".")[-1].lower()

            if file_ext == "wav":
                # Already WAV, just copy
                return True

            # Convert using pydub
            audio = AudioSegment.from_file(input_path, format=file_ext)
            audio = audio.set_frame_rate(16000).set_channels(1)  # 16kHz mono
            audio.export(output_path, format="wav")

            logger.info(f"Converted {file_ext} to WAV: {output_path}")
            return True

        except Exception as e:
            logger.error(f"Error converting audio to WAV: {e}")
            return False

    @staticmethod
    def preprocess_audio(file_path: str) -> Optional[np.ndarray]:
        """
        Preprocess audio for speech recognition
        Returns normalized audio array at 16kHz
        """
        try:
            # Load audio at 16kHz
            audio_array, sample_rate = librosa.load(file_path, sr=16000)

            # Validate audio
            if len(audio_array) == 0:
                logger.error("Empty audio file")
                return None

            # Normalize
            audio_array = audio_array.astype(np.float32)

            # Remove silence from beginning and end
            audio_array, _ = librosa.effects.trim(audio_array, top_db=20)

            logger.info(f"Audio preprocessed: {len(audio_array)} samples, {len(audio_array)/16000:.2f}s")
            return audio_array

        except Exception as e:
            logger.error(f"Error preprocessing audio: {e}")
            return None

    @staticmethod
    def save_audio_file(
        file_content: bytes,
        user_id: int,
        character_id: int,
        original_filename: str
    ) -> Optional[str]:
        """
        Save audio file to storage
        Path format: uploads/{user_id}/{character_id}/{timestamp}_{filename}
        Returns: file path or None if failed
        """
        try:
            # Create directory structure
            user_dir = Path(settings.UPLOAD_DIR) / str(user_id) / str(character_id)
            user_dir.mkdir(parents=True, exist_ok=True)

            # Generate unique filename with timestamp
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
            file_ext = original_filename.split(".")[-1].lower()
            filename = f"{timestamp}.{file_ext}"

            file_path = user_dir / filename
            temp_path = user_dir / f"temp_{filename}"

            # Save temporary file
            with open(temp_path, "wb") as f:
                f.write(file_content)

            # Convert to WAV if needed
            wav_path = user_dir / f"{timestamp}.wav"
            if file_ext != "wav":
                if AudioService.convert_to_wav(str(temp_path), str(wav_path)):
                    os.remove(temp_path)  # Remove temp file
                    file_path = wav_path
                else:
                    os.remove(temp_path)
                    return None
            else:
                os.rename(temp_path, file_path)

            logger.info(f"Audio file saved: {file_path}")
            return str(file_path)

        except Exception as e:
            logger.error(f"Error saving audio file: {e}")
            return None

    @staticmethod
    def delete_audio_file(file_path: str) -> bool:
        """Delete audio file from storage"""
        try:
            if os.path.exists(file_path):
                os.remove(file_path)
                logger.info(f"Audio file deleted: {file_path}")
                return True
            return False
        except Exception as e:
            logger.error(f"Error deleting audio file: {e}")
            return False


# Global instance
audio_service = AudioService()
