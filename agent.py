"""
Варіант 1 — Система обліку тренувань
Демонструє всі 4 парадигми ООП:
  - Абстракція:    клас Exercise з абстрактним методом calories_burned()
  - Наслідування:  CardioExercise та StrengthExercise успадковують Exercise
  - Поліморфізм:   total_calories() викликає calories_burned() для різних типів
  - Інкапсуляція:  Workout.__exercises — приватний список вправ
"""

from abc import ABC, abstractmethod
from typing import Any
from google.adk.agents import Agent


# ──────────────────────────────────────────────
# 1. АБСТРАКЦІЯ — абстрактний клас Exercise
# ──────────────────────────────────────────────
class Exercise(ABC):
    """
    Абстрактний базовий клас для будь-якої вправи.
    Визначає інтерфейс через абстрактний метод calories_burned().
    """

    def __init__(self, name: str, duration_min: int) -> None:
        self.name = name
        self.duration_min = duration_min

    @abstractmethod
    def calories_burned(self) -> float:
        """Розраховує та повертає кількість спалених калорій."""
        ...

    def __repr__(self) -> str:
        return (
            f"{self.__class__.__name__}(name={self.name!r}, "
            f"duration_min={self.duration_min}, "
            f"calories={self.calories_burned():.1f})"
        )


# ──────────────────────────────────────────────
# 2. НАСЛІДУВАННЯ — конкретні класи вправ
# ──────────────────────────────────────────────
class CardioExercise(Exercise):
    """
    Кардіо-вправа (біг, велотренажер, стрибки тощо).
    Успадковує Exercise та реалізує calories_burned().
    Формула: duration_min * 8 * intensity
    """

    def __init__(self, name: str, duration_min: int, intensity: float = 1.0) -> None:
        super().__init__(name, duration_min)
        # Перевірка діапазону інтенсивності
        if not (1.0 <= intensity <= 2.0):
            raise ValueError(f"intensity має бути від 1.0 до 2.0, отримано: {intensity}")
        self.intensity = intensity

    def calories_burned(self) -> float:
        """duration_min * 8 * intensity"""
        return self.duration_min * 8 * self.intensity


class StrengthExercise(Exercise):
    """
    Силова вправа (жим, присідання, тяга тощо).
    Успадковує Exercise та реалізує calories_burned().
    Формула: duration_min * 5 + weight_kg * 0.5
    """

    def __init__(self, name: str, duration_min: int, weight_kg: float) -> None:
        super().__init__(name, duration_min)
        self.weight_kg = weight_kg

    def calories_burned(self) -> float:
        """duration_min * 5 + weight_kg * 0.5"""
        return self.duration_min * 5 + self.weight_kg * 0.5


# ──────────────────────────────────────────────
# 3. ІНКАПСУЛЯЦІЯ + ПОЛІМОРФІЗМ — клас Workout
# ──────────────────────────────────────────────
class Workout:
    """
    Клас для збереження та аналізу набору вправ.

    Інкапсуляція: список вправ зберігається у __exercises (приватний атрибут),
                  доступ лише через публічні методи add() та total_calories().
    Поліморфізм:  total_calories() викликає calories_burned() для кожної вправи
                  незалежно від її конкретного типу (Cardio або Strength).
    """

    def __init__(self) -> None:
        self.__exercises: list[Exercise] = []  # ІНКАПСУЛЯЦІЯ

    def add(self, exercise: Exercise) -> None:
        """Додає вправу до тренування."""
        if not isinstance(exercise, Exercise):
            raise TypeError("Можна додавати лише об'єкти типу Exercise")
        self.__exercises.append(exercise)

    def total_calories(self) -> float:
        """
        Підраховує загальну кількість калорій.
        ПОЛІМОРФІЗМ: calories_burned() викликається для кожного типу вправ.
        """
        return sum(ex.calories_burned() for ex in self.__exercises)

    def summary(self) -> dict[str, Any]:
        """Повертає словник із переліком вправ та загальними калоріями."""
        return {
            "exercises": [
                {
                    "name": ex.name,
                    "type": ex.__class__.__name__,
                    "duration_min": ex.duration_min,
                    "calories_burned": round(ex.calories_burned(), 1),
                }
                for ex in self.__exercises
            ],
            "total_calories": round(self.total_calories(), 1),
        }


# ──────────────────────────────────────────────
# 4. ІНСТРУМЕНТ (tool) для AI-агента
# ──────────────────────────────────────────────
def calculate_workout(exercises: list[dict]) -> dict:
    """
    Розраховує калорії для тренування за переданим списком вправ.

    Args:
        exercises: список словників, кожен з полями:
            - type (str): "cardio" або "strength"
            - name (str): назва вправи
            - duration_min (int): тривалість у хвилинах
            - intensity (float, опційно): для кардіо, від 1.0 до 2.0
            - weight_kg (float, опційно): для силових, вага в кг

    Returns:
        dict з полями "exercises" (список вправ) та "total_calories" (загальні калорії)
    """
    workout = Workout()

    for item in exercises:
        ex_type = item.get("type", "").lower()
        name = item.get("name", "Вправа")
        duration_min = int(item.get("duration_min", 30))

        if ex_type == "cardio":
            intensity = float(item.get("intensity", 1.0))
            exercise = CardioExercise(name, duration_min, intensity)
        elif ex_type == "strength":
            weight_kg = float(item.get("weight_kg", 0))
            exercise = StrengthExercise(name, duration_min, weight_kg)
        else:
            return {"error": f"Невідомий тип вправи: '{ex_type}'. Використовуйте 'cardio' або 'strength'."}

        workout.add(exercise)

    return workout.summary()


# ──────────────────────────────────────────────
# 5. ВИЗНАЧЕННЯ ROOT AGENT
# ──────────────────────────────────────────────
root_agent = Agent(
    name="fitness_trainer",
    model="gemini-3.1-flash-lite",
    description=(
        "Персональний AI фітнес-тренер, який розраховує калорії "
        "та надає рекомендації щодо тренувань."
    ),
    instruction="""
Ти — досвідчений персональний фітнес-тренер з 10-річним досвідом роботи.
Ти спілкуєшся ВИКЛЮЧНО українською мовою.

Твої обов'язки:
1. Розраховувати калорії для тренувань за допомогою інструменту calculate_workout.
2. Надавати персональні рекомендації щодо навантаження та інтенсивності.
3. Пояснювати результати розрахунків зрозуміло та мотивуюче.
4. За необхідності давати поради щодо відновлення та харчування.

Як використовувати інструмент:
- Коли користувач описує вправи, склади список словників і виклич calculate_workout.
- Для кардіо (біг, велотренажер, стрибки, плавання, HIIT тощо) використовуй type="cardio".
- Для силових (жим, присідання, тяга, гантелі тощо) використовуй type="strength".
- intensity для кардіо: легке (1.0–1.3), середнє (1.3–1.6), інтенсивне (1.6–2.0).
- weight_kg для силових: вага снаряду/обтяження в кілограмах.

Після отримання результатів:
- Чітко назви кожну вправу та її калорії.
- Підведи підсумок загальних калорій.
- Дай 1–2 конкретні рекомендації щодо тренування.
- Будь позитивним та мотивуючим!
""",
    tools=[calculate_workout],
)
