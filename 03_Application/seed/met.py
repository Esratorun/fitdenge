"""SRS Ek A – MET değerleri (BR-12). Testler bu tablodaki değerlere göre yazılır."""

from fitdenge.models import WorkoutType

MET_VALUES: tuple[tuple[WorkoutType, str, str], ...] = (
    (WorkoutType.WALKING, "Yürüyüş", "3.5"),
    (WorkoutType.RUNNING, "Koşu", "8.0"),
    (WorkoutType.CYCLING, "Bisiklet", "6.8"),
    (WorkoutType.FITNESS, "Fitness (ağırlık)", "5.0"),
    (WorkoutType.SWIMMING, "Yüzme", "6.0"),
    (WorkoutType.OTHER, "Diğer", "4.0"),
)
