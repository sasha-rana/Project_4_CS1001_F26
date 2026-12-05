import math
import sys

import build_data
import hw3
from data import CountyDemographics


# The field names accepted by numeric filters, population, and percent
# operations. Each maps to (category, key) within a CountyDemographics.
SUPPORTED_FIELDS: dict[str, tuple[str, str]] = {
    "Education.Bachelor's Degree or Higher":
        ('Education', "Bachelor's Degree or Higher"),
    'Education.High School or Higher':
        ('Education', 'High School or Higher'),
    'Ethnicities.American Indian and Alaska Native Alone':
        ('Ethnicities', 'American Indian and Alaska Native Alone'),
    'Ethnicities.Asian Alone':
        ('Ethnicities', 'Asian Alone'),
    'Ethnicities.Black Alone':
        ('Ethnicities', 'Black Alone'),
    'Ethnicities.Hispanic or Latino':
        ('Ethnicities', 'Hispanic or Latino'),
    'Ethnicities.Native Hawaiian and Other Pacific Islander Alone':
        ('Ethnicities', 'Native Hawaiian and Other Pacific Islander Alone'),
    'Ethnicities.Two or More Races':
        ('Ethnicities', 'Two or More Races'),
    'Ethnicities.White Alone':
        ('Ethnicities', 'White Alone'),
    'Ethnicities.White Alone, not Hispanic or Latino':
        ('Ethnicities', 'White Alone, not Hispanic or Latino'),
    'Income.Persons Below Poverty Level':
        ('Income', 'Persons Below Poverty Level'),
}

# Number of arguments (after the operation name) each operation requires.
OPERATION_ARG_COUNTS: dict[str, int] = {
    'display': 0,
    'filter-state': 1,
    'filter-gt': 2,
    'filter-lt': 2,
    'population-total': 0,
    'population': 1,
    'percent': 1,
}


# A parsed, validated operation.
class Operation:
    # Initialize a new Operation.
    # input: the operation name, such as 'filter-gt'
    # input: the validated arguments (strings and floats)
    def __init__(self, name: str, args: list):
        self.name = name
        self.args = args

    # Operations are equal when their names and arguments match.
    # input: another object
    # output: True if equal, otherwise False
    def __eq__(self, other) -> bool:
        return (isinstance(other, Operation) and self.name == other.name
                and self.args == other.args)

    # Provide a developer-friendly string representation.
    # output: string representation
    def __repr__(self) -> str:
        return 'Operation({!r}, {!r})'.format(self.name, self.args)


# ---------------------------------------------------------------------------
# Parsing
# ---------------------------------------------------------------------------

# Confirm that a field name is one of the supported fields.
# input: a field name, such as 'Education.High School or Higher'
# output: the same field name if it is supported
# raises: ValueError if the field is not supported
def parse_field(field: str) -> str:
    if field not in SUPPORTED_FIELDS:
        raise ValueError('unsupported field "{}"'.format(field))
    return field


# Convert a numeric argument to a finite float.
# input: the argument text, such as '60' or '12.5'
# output: the value as a float
# raises: ValueError if the text is not a finite number
def parse_number(text: str) -> float:
    try:
        value = float(text)
    except ValueError:
        raise ValueError('invalid number "{}"'.format(text)) from None
    if not math.isfinite(value):
        raise ValueError('invalid number "{}"'.format(text))
    return value


# Parse one nonblank line into an Operation.
# input: a line of text from an operations file
# output: the corresponding Operation
# raises: ValueError describing the problem if the line is malformed
def parse_operation(line: str) -> Operation:
    parts = [part.strip() for part in line.strip().split(':')]
    name = parts[0]
    args = parts[1:]
    if name not in OPERATION_ARG_COUNTS:
        raise ValueError('unknown operation "{}"'.format(name))
    expected = OPERATION_ARG_COUNTS[name]
    if len(args) != expected:
        raise ValueError('"{}" expects {} argument(s) but got {}'.format(
            name, expected, len(args)))

    if name == 'filter-state':
        if args[0] == '':
            raise ValueError('missing state abbreviation')
        return Operation(name, [args[0]])
    if name in ('filter-gt', 'filter-lt'):
        return Operation(name, [parse_field(args[0]), parse_number(args[1])])
    if name in ('population', 'percent'):
        return Operation(name, [parse_field(args[0])])
    return Operation(name, [])


# Pair each nonblank line with its one-based line number.
# input: the lines of an operations file
# output: a list of (line number, stripped line) for nonblank lines
def numbered_lines(lines: list[str]) -> list[tuple[int, str]]:
    result = []
    for index, line in enumerate(lines, start=1):
        stripped = line.strip()
        if stripped != '':
            result.append((index, stripped))
    return result


# ---------------------------------------------------------------------------
# Computation (no printing)
# ---------------------------------------------------------------------------

# Select the counties whose field value is strictly greater or less than a
# threshold, using the Project 3 filter functions.
# input: a list of CountyDemographics objects
# input: a supported field name
# input: the threshold
# input: True for greater than, False for less than
# output: a new list of matching counties
def filter_by_field(counties: list[CountyDemographics], field: str,
                    threshold: float,
                    greater: bool) -> list[CountyDemographics]:
    category, key = SUPPORTED_FIELDS[parse_field(field)]
    if category == 'Education':
        if greater:
            return hw3.education_greater_than(counties, key, threshold)
        return hw3.education_less_than(counties, key, threshold)
    if category == 'Ethnicities':
        if greater:
            return hw3.ethnicity_greater_than(counties, key, threshold)
        return hw3.ethnicity_less_than(counties, key, threshold)
    if greater:
        return hw3.below_poverty_level_greater_than(counties, threshold)
    return hw3.below_poverty_level_less_than(counties, threshold)


# Estimate the 2014 subpopulation for a field, using Project 3 functions.
# input: a list of CountyDemographics objects
# input: a supported field name
# output: the sum of population * percentage / 100 over the counties
def field_population(counties: list[CountyDemographics],
                     field: str) -> float:
    category, key = SUPPORTED_FIELDS[parse_field(field)]
    if category == 'Education':
        return hw3.population_by_education(counties, key)
    if category == 'Ethnicities':
        return hw3.population_by_ethnicity(counties, key)
    return hw3.population_below_poverty_level(counties)


# Compute the population-weighted percentage for a field.
# input: a list of CountyDemographics objects
# input: a supported field name
# output: 100 * estimated subpopulation / total 2014 population
# raises: ValueError if the total population is zero
def field_percent(counties: list[CountyDemographics], field: str) -> float:
    if hw3.population_total(counties) == 0:
        raise ValueError('percentage is undefined because the total '
                         'population is 0')
    category, key = SUPPORTED_FIELDS[parse_field(field)]
    if category == 'Education':
        return hw3.percent_by_education(counties, key)
    if category == 'Ethnicities':
        return hw3.percent_by_ethnicity(counties, key)
    return hw3.percent_below_poverty_level(counties)


# Format one county as readable text.
# input: a CountyDemographics object
# output: a multi-line string with the county, state, and demographics
def format_county(county: CountyDemographics) -> str:
    lines = ['{}, {}'.format(county.county, county.state)]
    lines.append('  2014 Population: {}'.format(
        county.population['2014 Population']))
    for label, values in (('Education', county.education),
                          ('Ethnicities', county.ethnicities),
                          ('Income', county.income)):
        lines.append('  {}:'.format(label))
        for key, value in values.items():
            lines.append('    {}: {}'.format(key, value))
    return '\n'.join(lines)


# Execute one operation against the current list of counties.
# input: the current list of CountyDemographics objects
# input: a validated Operation
# output: (the new current list, the lines of text to print)
# raises: ValueError if the operation cannot be completed; the caller's
#         current list is not modified
def execute_operation(counties: list[CountyDemographics],
                      op: Operation
                      ) -> tuple[list[CountyDemographics], list[str]]:
    if op.name == 'display':
        return counties, [format_county(c) for c in counties]
    if op.name == 'filter-state':
        result = hw3.filter_by_state(counties, op.args[0])
        return result, ['Filter: state == {} ({} entries)'.format(
            op.args[0], len(result))]
    if op.name in ('filter-gt', 'filter-lt'):
        field, threshold = op.args
        greater = op.name == 'filter-gt'
        result = filter_by_field(counties, field, threshold, greater)
        return result, ['Filter: {} {} {} ({} entries)'.format(
            field, 'gt' if greater else 'lt', threshold, len(result))]
    if op.name == 'population-total':
        return counties, ['2014 population: {}'.format(
            hw3.population_total(counties))]
    if op.name == 'population':
        field = op.args[0]
        return counties, ['2014 {} population: {}'.format(
            field, field_population(counties, field))]
    if op.name == 'percent':
        field = op.args[0]
        return counties, ['2014 {} percentage: {}'.format(
            field, field_percent(counties, field))]
    raise ValueError('unknown operation "{}"'.format(op.name))


# ---------------------------------------------------------------------------
# File I/O and terminal output
# ---------------------------------------------------------------------------

# Read every line of an operations file.
# input: the path to the file
# output: the file's lines
# raises: OSError if the file cannot be opened or read
def read_lines(path: str) -> list[str]:
    with open(path, 'r') as file:
        return file.readlines()


# Parse and run every operation, printing results and line-level errors.
# input: the full list of counties
# input: the lines of the operations file
# output: None (prints to the terminal)
def process_operations(counties: list[CountyDemographics],
                       lines: list[str]) -> None:
    current = list(counties)
    for line_number, text in numbered_lines(lines):
        try:
            op = parse_operation(text)
            current, output = execute_operation(current, op)
        except ValueError as error:
            print('Error on line {}: {}'.format(line_number, error))
            continue
        for out_line in output:
            print(out_line)


# Validate the command-line arguments.
# input: the full argument list (sys.argv)
# output: the operations file path
# raises: ValueError if there is not exactly one argument
def get_ops_path(argv: list[str]) -> str:
    if len(argv) != 2:
        raise ValueError('usage: python hw4.py <operations file>')
    return argv[1]


# Run the program.
# input: none (reads sys.argv)
# output: None
def main() -> None:
    try:
        path = get_ops_path(sys.argv)
    except ValueError as error:
        print('Error: {}'.format(error))
        sys.exit(1)
    try:
        lines = read_lines(path)
    except OSError as error:
        print('Error: unable to open "{}": {}'.format(
            path, error.strerror))
        sys.exit(1)

    counties = build_data.get_data()
    print('{} records loaded'.format(len(counties)))
    process_operations(counties, lines)


if __name__ == '__main__':
    main()
