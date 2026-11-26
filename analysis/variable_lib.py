import operator
from functools import reduce
from ehrql import days
from ehrql.tables.tpp import (emergency_care_attendances, practice_registrations)

def any_of(conditions):
    return reduce(operator.or_, conditions)

# Identify registration periods that overlap with a given interval
def get_eligible_registrations(start_date, end_date):
    """
    Returns all registrations where at least one active registration date is within the specified interval

    Returns:
        Table: Filtered registrations table.
    """

    return (
        practice_registrations
        .where(
            # starting during period
            practice_registrations.start_date
            .is_on_or_between(start_date, end_date) |

            # ending during period
            practice_registrations.end_date
            .is_on_or_between(start_date, end_date) |

            # starting before and ending after
            (
              practice_registrations.start_date.is_on_or_before(start_date) &
              (practice_registrations.end_date.is_on_or_after(end_date + days(1)) |
              practice_registrations.end_date.is_null())
            )
        )
    )

def emergency_care_diagnosis_matches(emergency_care_attendances, codelist):
    conditions = [
        getattr(emergency_care_attendances, column_name).is_in(codelist)
        for column_name in [f"diagnosis_{i:02d}" for i in range(1, 3)]
    ]
    return emergency_care_attendances.where(any_of(conditions))
