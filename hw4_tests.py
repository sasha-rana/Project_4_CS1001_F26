import unittest

import data
import hw4
from hw4 import Operation


# Small, controlled data for testing. Do not modify these objects.
county_a = data.CountyDemographics(
    {'Percent 65 and Older': 13.8, 'Percent Under 18 Years': 25.2,
     'Percent Under 5 Years': 6.0},
    'Alpha County',
    {"Bachelor's Degree or Higher": 20.0, 'High School or Higher': 80.0},
    {'American Indian and Alaska Native Alone': 0.5, 'Asian Alone': 1.0,
     'Black Alone': 18.0, 'Hispanic or Latino': 50.0,
     'Native Hawaiian and Other Pacific Islander Alone': 0.1,
     'Two or More Races': 2.0, 'White Alone': 77.0,
     'White Alone, not Hispanic or Latino': 40.0},
    {'Per Capita Income': 24000, 'Persons Below Poverty Level': 10.0,
     'Median Household Income': 50000},
    {'2010 Population': 900, '2014 Population': 1000,
     'Population Percent Change': 1.5, 'Population per Square Mile': 91.8},
    'CA')

county_b = data.CountyDemographics(
    {'Percent 65 and Older': 15.0, 'Percent Under 18 Years': 25.0,
     'Percent Under 5 Years': 6.0},
    'Beta County',
    {"Bachelor's Degree or Higher": 60.0, 'High School or Higher': 95.0},
    {'American Indian and Alaska Native Alone': 1.0, 'Asian Alone': 30.0,
     'Black Alone': 2.0, 'Hispanic or Latino': 10.0,
     'Native Hawaiian and Other Pacific Islander Alone': 0.2,
     'Two or More Races': 3.0, 'White Alone': 60.0,
     'White Alone, not Hispanic or Latino': 55.0},
    {'Per Capita Income': 40000, 'Persons Below Poverty Level': 20.0,
     'Median Household Income': 80000},
    {'2010 Population': 2900, '2014 Population': 3000,
     'Population Percent Change': 3.0, 'Population per Square Mile': 200.0},
    'CA')

county_c = data.CountyDemographics(
    {'Percent 65 and Older': 18.0, 'Percent Under 18 Years': 21.0,
     'Percent Under 5 Years': 6.5},
    'Gamma County',
    {"Bachelor's Degree or Higher": 40.0, 'High School or Higher': 70.0},
    {'American Indian and Alaska Native Alone': 1.7, 'Asian Alone': 0.4,
     'Black Alone': 0.7, 'Hispanic or Latino': 4.0,
     'Native Hawaiian and Other Pacific Islander Alone': 0.0,
     'Two or More Races': 2.2, 'White Alone': 95.0,
     'White Alone, not Hispanic or Latino': 91.0},
    {'Per Capita Income': 28000, 'Persons Below Poverty Level': 30.0,
     'Median Household Income': 55000},
    {'2010 Population': 0, '2014 Population': 0,
     'Population Percent Change': 0.0, 'Population per Square Mile': 0.0},
    'WY')

counties = [county_a, county_b, county_c]

BACH = "Education.Bachelor's Degree or Higher"
HS = 'Education.High School or Higher'
HISP = 'Ethnicities.Hispanic or Latino'
POV = 'Income.Persons Below Poverty Level'


class TestCases(unittest.TestCase):
    # parse_field
    def test_parse_field_valid(self):
        self.assertEqual(hw4.parse_field(BACH), BACH)
        self.assertEqual(hw4.parse_field(POV), POV)

    def test_parse_field_invalid(self):
        self.assertRaises(ValueError, hw4.parse_field,
                          'Education.High School or')
        # field names are case-sensitive
        self.assertRaises(ValueError, hw4.parse_field,
                          'education.high school or higher')

    # parse_number
    def test_parse_number_valid(self):
        self.assertAlmostEqual(hw4.parse_number('60'), 60.0)
        self.assertAlmostEqual(hw4.parse_number('-2.5'), -2.5)

    def test_parse_number_invalid(self):
        self.assertRaises(ValueError, hw4.parse_number, 'burrito')
        self.assertRaises(ValueError, hw4.parse_number, '')
        self.assertRaises(ValueError, hw4.parse_number, 'nan')

    # parse_operation
    def test_parse_operation_filter(self):
        self.assertEqual(
            hw4.parse_operation(' filter-gt : {} : 60 \n'.format(BACH)),
            Operation('filter-gt', [BACH, 60.0]))
        self.assertEqual(hw4.parse_operation('filter-state:CA'),
                         Operation('filter-state', ['CA']))

    def test_parse_operation_no_args(self):
        self.assertEqual(hw4.parse_operation('display'),
                         Operation('display', []))
        self.assertEqual(hw4.parse_operation('population-total'),
                         Operation('population-total', []))
        self.assertEqual(hw4.parse_operation('percent:' + POV),
                         Operation('percent', [POV]))

    def test_parse_operation_errors(self):
        self.assertRaises(ValueError, hw4.parse_operation,
                          'invalid:{}:10'.format(HS))
        self.assertRaises(ValueError, hw4.parse_operation,
                          'filter-lt:{}:10:12'.format(HS))
        self.assertRaises(ValueError, hw4.parse_operation,
                          'filter-gt:{}:burrito'.format(HS))
        self.assertRaises(ValueError, hw4.parse_operation,
                          'filter-lt:Education.High School or:60')
        self.assertRaises(ValueError, hw4.parse_operation, 'filter-state:')
        self.assertRaises(ValueError, hw4.parse_operation, 'display:extra')

    # numbered_lines
    def test_numbered_lines_skips_blank(self):
        self.assertEqual(hw4.numbered_lines(['display\n', '\n', '  \n',
                                             'population-total\n']),
                         [(1, 'display'), (4, 'population-total')])

    def test_numbered_lines_empty(self):
        self.assertEqual(hw4.numbered_lines([]), [])
        self.assertEqual(hw4.numbered_lines(['\n']), [])

    # filter_by_field
    def test_filter_by_field_gt_strict(self):
        self.assertEqual(hw4.filter_by_field(counties, BACH, 40, True),
                         [county_b])
        self.assertEqual(hw4.filter_by_field(counties, POV, 15, True),
                         [county_b, county_c])

    def test_filter_by_field_lt_strict(self):
        self.assertEqual(hw4.filter_by_field(counties, HS, 80, False),
                         [county_c])
        self.assertEqual(hw4.filter_by_field(counties, HISP, 4, False), [])

    # field_population
    def test_field_population(self):
        self.assertAlmostEqual(hw4.field_population(counties, BACH), 2000.0)
        self.assertAlmostEqual(hw4.field_population(counties, POV), 700.0)

    def test_field_population_empty(self):
        self.assertEqual(hw4.field_population([], HISP), 0)

    # field_percent
    def test_field_percent_weighted(self):
        # (1000*50 + 3000*10) / 4000 = 20.0, not the average 30.0
        self.assertAlmostEqual(hw4.field_percent(counties, HISP), 20.0)
        self.assertAlmostEqual(hw4.field_percent(counties, POV), 17.5)

    def test_field_percent_zero_population(self):
        self.assertRaises(ValueError, hw4.field_percent, [], POV)
        self.assertRaises(ValueError, hw4.field_percent, [county_c], POV)

    # execute_operation
    def test_execute_filter_replaces_list(self):
        result, output = hw4.execute_operation(
            counties, Operation('filter-state', ['CA']))
        self.assertEqual(result, [county_a, county_b])
        self.assertEqual(output, ['Filter: state == CA (2 entries)'])
        self.assertEqual(len(counties), 3)  # original list preserved

    def test_execute_chained_filters_and_empty(self):
        current, _ = hw4.execute_operation(
            counties, Operation('filter-state', ['CA']))
        current, output = hw4.execute_operation(
            current, Operation('filter-gt', [BACH, 60.0]))
        self.assertEqual(current, [])
        self.assertEqual(output,
                         ['Filter: {} gt 60.0 (0 entries)'.format(BACH)])
        current, output = hw4.execute_operation(
            current, Operation('population-total', []))
        self.assertEqual(output, ['2014 population: 0'])

    def test_execute_non_filters_keep_list(self):
        result, output = hw4.execute_operation(
            counties, Operation('population', [POV]))
        self.assertIs(result, counties)
        self.assertEqual(output,
                         ['2014 {} population: 700.0'.format(POV)])
        result, output = hw4.execute_operation(
            counties, Operation('display', []))
        self.assertIs(result, counties)
        self.assertEqual(len(output), 3)

    def test_execute_percent_zero_population(self):
        self.assertRaises(ValueError, hw4.execute_operation, [],
                          Operation('percent', [POV]))

    # format_county
    def test_format_county(self):
        text = hw4.format_county(county_a)
        self.assertTrue(text.startswith('Alpha County, CA'))
        self.assertIn('Persons Below Poverty Level: 10.0', text)

    def test_format_county_other(self):
        text = hw4.format_county(county_c)
        self.assertIn('Gamma County, WY', text)
        self.assertIn('2014 Population: 0', text)

    # get_ops_path
    def test_get_ops_path_valid(self):
        self.assertEqual(hw4.get_ops_path(['hw4.py', 'inputs/ca.ops']),
                         'inputs/ca.ops')

    def test_get_ops_path_invalid(self):
        self.assertRaises(ValueError, hw4.get_ops_path, ['hw4.py'])
        self.assertRaises(ValueError, hw4.get_ops_path,
                          ['hw4.py', 'a.ops', 'b.ops'])


if __name__ == '__main__':
    unittest.main()
