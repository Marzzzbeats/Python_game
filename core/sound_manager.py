import os
import random
from pathlib import Path
import pygame


class SoundManager:
    """Gestionnaire audio centralisé pour les effets sonores (SFX) et la musique."""

    _initialized: bool = False
    _available: bool = False
    _sounds: dict[str, pygame.mixer.Sound] = {}
    _last_played: dict[str, int] = {}

    sfx_volume: float = 0.6
    music_volume: float = 0.4
    muted: bool = False

    SFX_GROUPS: dict[str, list[str]] = {
        "shoot": ["shoot1.wav"],
        "cast": ["cast.wav"],
        "click": ["click_1.wav", "click_2.wav", "click_3.wav"],
        "hit": ["hit_2.wav", "hit_3.wav"],
        "player_hit": ["hit_1.wav"],
        "enemy_death": ["death_1.wav", "death_2.wav", "death_3.wav"],
        "player_death": ["death_4.wav"],
        "door_open": ["powerUp2.wav"],
        "upgrade": ["powerUp.wav"],
        "room_clear": ["synth.wav"],
    }

    DEFAULT_GROUP_VOLUMES: dict[str, float] = {
        "shoot": 0.35,
        "cast": 0.5,
        "click": 0.5,
        "hit": 0.55,
        "player_hit": 0.8,
        "enemy_death": 0.65,
        "player_death": 0.9,
        "door_open": 0.45,
        "upgrade": 0.45,
        "room_clear": 0.4,
    }

    @classmethod
    def init(cls, sounds_dir: str | Path = Path("assets") / "sounds", channels: int = 16) -> bool:
        """Initialise le mixer pygame et précharge les sons du dossier."""
        if cls._initialized:
            return cls._available

        cls._initialized = True
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init(frequency=44100, size=-16, channels=2, buffer=512)
            pygame.mixer.set_num_channels(channels)
            cls._available = True
        except pygame.error:
            cls._available = False
            return False

        cls._preload_directory(Path(sounds_dir))
        return True

    @classmethod
    def _preload_directory(cls, sounds_dir: Path) -> None:
        """Charge tous les fichiers audio supportés présents dans le dossier."""
        if not sounds_dir.is_dir():
            return

        for file_path in sorted(sounds_dir.iterdir()):
            if file_path.is_file() and file_path.suffix.lower() in {".wav", ".ogg", ".mp3"}:
                try:
                    cls._sounds[file_path.name] = pygame.mixer.Sound(str(file_path))
                except pygame.error:
                    pass

    @classmethod
    def register_sound(cls, key: str, path: str | Path, group: str | None = None, group_volume: float | None = None) -> bool:
        """Charge un son supplémentaire et l'ajoute optionnellement à un groupe."""
        if not cls._initialized:
            cls.init()
        if not cls._available:
            return False

        file_path = Path(path)
        if not file_path.is_file():
            return False

        try:
            cls._sounds[key] = pygame.mixer.Sound(str(file_path))
        except pygame.error:
            return False

        if group is not None:
            cls.SFX_GROUPS.setdefault(group, [])
            if key not in cls.SFX_GROUPS[group]:
                cls.SFX_GROUPS[group].append(key)
            if group_volume is not None:
                cls.DEFAULT_GROUP_VOLUMES[group] = max(0.0, min(1.0, group_volume))

        return True

    @classmethod
    def play(
        cls,
        name: str,
        volume: float | None = None,
        cooldown_ms: int = 45,
        volume_jitter: float = 0.05,
    ) -> None:
        """Joue un effet sonore (nom de groupe ou clé/fichier) sur un canal dédié."""
        if not cls._initialized:
            cls.init()
        if not cls._available or cls.muted:
            return

        now = pygame.time.get_ticks()
        last = cls._last_played.get(name, -cooldown_ms)
        if now - last < cooldown_ms:
            return

        candidates = cls.SFX_GROUPS.get(name)
        filename = random.choice(candidates) if candidates else name

        sound = cls._sounds.get(filename)
        if sound is None:
            return

        base_vol = cls.DEFAULT_GROUP_VOLUMES.get(name, 1.0) if volume is None else volume
        jitter = random.uniform(-volume_jitter, volume_jitter) if volume_jitter > 0 else 0.0
        final_vol = max(0.0, min(1.0, (base_vol + jitter) * cls.sfx_volume))

        channel = pygame.mixer.find_channel(True)
        if channel is not None:
            channel.set_volume(final_vol)
            channel.play(sound)
        else:
            sound.set_volume(final_vol)
            sound.play()

        cls._last_played[name] = now

    @classmethod
    def set_sfx_volume(cls, volume: float) -> None:
        """Définit le volume global des effets sonores (0.0 à 1.0)."""
        cls.sfx_volume = max(0.0, min(1.0, volume))

    @classmethod
    def set_music_volume(cls, volume: float) -> None:
        """Définit le volume de la musique de fond (0.0 à 1.0)."""
        cls.music_volume = max(0.0, min(1.0, volume))
        if cls._available:
            pygame.mixer.music.set_volume(0.0 if cls.muted else cls.music_volume)

    @classmethod
    def toggle_mute(cls) -> bool:
        """Active ou désactive le mode muet et retourne le nouvel état."""
        cls.muted = not cls.muted
        if cls._available:
            if cls.muted:
                pygame.mixer.stop()
                pygame.mixer.music.set_volume(0.0)
            else:
                pygame.mixer.music.set_volume(cls.music_volume)
        return cls.muted

    @classmethod
    def play_music(cls, path: str | Path, loops: int = -1, fade_ms: int = 500) -> None:
        """Lance une piste musicale en boucle si le fichier existe."""
        if not cls._initialized:
            cls.init()
        file_path = Path(path)
        if not cls._available or not file_path.is_file():
            return

        try:
            pygame.mixer.music.load(str(file_path))
            pygame.mixer.music.set_volume(0.0 if cls.muted else cls.music_volume)
            pygame.mixer.music.play(loops=loops, fade_ms=fade_ms)
        except pygame.error:
            pass

    @classmethod
    def stop_music(cls, fade_ms: int = 300) -> None:
        """Arrête la musique en cours avec un fondu optionnel."""
        if cls._available:
            pygame.mixer.music.fadeout(fade_ms)

    @classmethod
    def shutdown(cls) -> None:
        """Libère les ressources audio à la fermeture du jeu."""
        if cls._available:
            pygame.mixer.stop()
            pygame.mixer.music.stop()
            pygame.mixer.quit()
        cls._sounds.clear()
        cls._last_played.clear()
        cls._initialized = False
        cls._available = False