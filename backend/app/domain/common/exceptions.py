class DomainException(Exception):
    """Base exception for all domain-specific errors."""

    pass


class InvalidWorkout(DomainException):
    """Raised when a workout plan or exercise does not satisfy domain invariants."""

    pass


class InvalidNutritionPlan(DomainException):
    """Raised when a nutrition plan or meal does not satisfy domain invariants."""

    pass


class InvalidMeasurement(DomainException):
    """Raised when a progress measurement (e.g. weight, body fat) is invalid."""

    pass


class InvalidGoal(DomainException):
    """Raised when user goals do not satisfy domain invariants."""

    pass
