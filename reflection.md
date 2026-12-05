# Project 4 — Data Reflection

## Computed results

Each value is the **population-weighted** percentage of people below the poverty level, using 2014 county populations, for the counties selected by that file's filter. Each is computed as 100 × (Σ population × poverty % / 100) / (Σ population), not as an average of the county percentages.

| File | Selection (county-level filter) | Counties | % below poverty level |
|---|---|---|---|
| `task2_a.ops` | High School or Higher < 80% | 767 | 21.10% |
| `task2_b.ops` | Bachelor's Degree or Higher > 40% | 124 | 11.07% |
| `task2_c.ops` | Hispanic or Latino > 40% | 145 | 19.80% |
| `task2_d.ops` | Hispanic or Latino < 40% | 2997 | 14.75% |

- **A** estimates the share of the combined population below the poverty line, across counties where fewer than 80% of adults have finished high school.
- **B** gives the same estimate for counties where more than 40% of adults hold a bachelor's degree or higher.
- **C** and **D** use the same field, *Ethnicities.Hispanic or Latino*. C covers counties where more than 40% of residents identify as Hispanic or Latino; D covers counties where fewer than 40% do. Counties at exactly 40% fall in neither group. All four selections had a nonzero population, so every percentage is defined.

## Why these results cannot be read as individual or causal relationships

The filters choose **counties**, not people. For example, result A says that counties with lower high-school completion rates have higher combined poverty rates. It does not say that the people without a diploma are the ones in poverty. Inferring individual behavior from group data like this is the *ecological fallacy*. One county-level pattern can come from many different individual-level patterns. These figures also come from observation, not an experiment, so they cannot show cause. Region, urban or rural setting, local job markets, cost of living, age structure, and historical policy differ between the groups of counties. Any of these could drive both the filtered variable and the poverty rate. The data shows an association, not an explanation.

## Limitation

The population estimates assume each county percentage applies to the full 2014 population. In fact, the education percentages are measured for adults 25 and older, and the poverty rate is measured for people whose poverty status was determined. The percentages also come from multi-year survey estimates with margins of error, and those margins are much wider in small counties. So the subpopulation counts are approximations, not exact counts.

## Additional information that would help

Individual-level or finer-grained data, such as census-tract or microdata (ACS PUMS) cross-tabulating poverty status with education or ethnicity, would help, along with each estimate's margin of error. Controls such as cost of living, median age, and urban/rural classification would also help separate these relationships from confounding regional factors.
