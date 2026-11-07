# Decision Records (ADRs) as described in our README.md

## D1: Mapping fiscal year → data year
Options: FY = Y+2 (GNI data year) | FY in force during Y
Choice: FY = Y+2
Reason: After some online research, we conclude that the actual data in these rows is collected within a calendar
        year X (for example 2015), and when this year is finished, it will become available for a dataset earliest
        in X+1 (2016), and the Fiscal Year therefore begins earliest in X+1 and has to end in X+2 (2016-2027),
        therefore the FY are always 2 ahead of the calendar years. (A FY is named after the year it ends in).
        However, this is not always reliable +2. But, we have a simple evidence that we can use:
        OGHIST.xlsx: Sheet "Thresholds", Rows 6 and 7 are linking those calendar years with fiscal years.
Affects: "How rich was that country in that year" is answered correctly now, but "Which label did that country have in that year"
        might get skewed now sometimes. (Some countries had name changes over time, for example: Yugoslavia).
Checked: OGHIST "Thresholds" Rows 6+7

