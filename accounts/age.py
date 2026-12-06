from datetime import date

MIN_SIGNUP_AGE = 13   # âge minimum pour créer un compte (à ajuster)
ADULT_AGE = 18        # âge à partir duquel les contenus pour adultes sont visibles


def compute_age(birth_date, today=None):
    """Âge en années complètes : date du jour moins date de naissance."""
    if not birth_date:
        return None
    today = today or date.today()
    years = today.year - birth_date.year
    if (today.month, today.day) < (birth_date.month, birth_date.day):
        years -= 1
    return years
