# Decision Records (ADRs)

as described in our README.md

# Datasources and Scopes

## D1: Mapping fiscal year to data year

Options: FY = Y+2 (GNI data year) | FY in force during Y
Choice: FY = Y+2
Reason: After some online research, we conclude that the actual data in these rows is collected within a calendar
        year X (for example 2015), and when this year is finished, it will become available for a dataset earliest
        in X+1 (2016), and the Fiscal Year therefore begins earliest in X+1 and has to end in X+2 (2016-2027),
        therefore the FY are always 2 ahead of the calendar years. (A FY is named after the year it ends in).
        However, this is not always reliable +2. But, we have a simple evidence that we can use:
        OGHIST.xlsx: Sheet "Thresholds", Rows 6 and 7 are linking those calendar years with fiscal years,
        as well as the sheet we actually use, "Country Analytical History" rows 5 and 6.
Affects: "How rich was that country in that year" is answered correctly now, but the income group (L, LM, UM, H) might
        change for a few country-years when they are close to the threshold, i.e. get a different label next year.
Checked: OGHIST "Thresholds" Rows 6+7

## D2: Available and Overlapping Year ranges in our datasets

Options: 2010-2023, 1960-2025, 1987-2025
Choice: 2010-2023
Reason: The overlapping and with available data years are 2010-2023:
        FAOSTAT: 2010-2023
        GDP: 1960 to 2025, but data is only available from 1990 to 2025
        OGHIST "Country Analytical History" FY89-FY27/1987-2025.
        OGHIST "Thresholds" calendar years 1970-2025 (FY27). The first columns have no FY.
Affects: Which columns we drop for the exceeding but unused ones in the other datasets and how
        many years we can span in the visualizations.
Checked: Looked into all datasets and sheets.

## D3: Reproducible Dataset Versions

Options: Committing the raw dataset downloads to git (hundrets of megabytes in the repo) | Stating the version and date when we downloaded
Choice: The version that we downloaded is documented here and in the readme. The big files will be git-ignored and other people have to download
        them on their own from the Live Websites.
Reason: Raw datasets are simply too big and this would not be a good practice.
Affects: We risk that the exact same dataset will no longer be available or no longer be the same in any point in the future from now on.
         Practices by those institutions who provide them, include, to accumulate new live data year by year as new columns,
         and leave the old historic data either as is, unchanged, or eventually revise them, so future downloads will not really reproduce earlier ones one by one.
         Also, the datasets will grow and the data we have today will still be part of future downloads. This also means, our code needs to be aware of that and
         extract the years we committed ourselves to (see D2), and drop any future
         years, so that our implementation does not break simply because of new years as well as providing reproducible outcomes.
Checked: FAOSTAT provides interactive filters for the years to be downloaded, but the download link we use is a living updated bulk download.

## D4: Income Level Operationalization

Options: GDP per capita + current US$ | GDP per capita + constant US$ | GDP per capita + PPP + current international $ | GDP per capita + PPP + constant 2021 international $ | GNI per capita + Atlas method
Choice: Two sets together: GDP per capita + PPP + constant 2021 international $ and the GNI per capita + Atlas method
Reason: The income group labels in the oghist dataset (L, LM, UM, H) are based on the GNI, we want to use them for group-based filtering
        and coloring, but the gdp is continuous and is more suitable to be used for its own correlations: it is correct for price
        levels across countries and corrects inflation too, while the GNI does neither of that. For comparing across countries, we
        need the gdp, not the gni.
Affects: The amount of data tables we have to join and visualization filters we have to implement, as well as the outcomes that become
        possible.
Checked: https://databank.worldbank.org/metadataglossary/world-development-indicators/series/NY.GDP.PCAP.PP.KD
         https://datahelpdesk.worldbank.org/knowledgebase/articles/201175-how-does-the-world-bank-code-its-indicators
         https://datahelpdesk.worldbank.org/knowledgebase/articles/114944-what-is-an-international-dollar
         https://datahelpdesk.worldbank.org/knowledgebase/articles/114942-what-is-the-difference-between-current-and-constan

# FAOSTAT Dataset

## D5: Wording "Consumption" vs. "Supply"

Options: Consumption | Supply
Choice: Supply
Reason: No data is available that actually measures consumption. We therefore should not wrongly claim that we visualize consumption
        when it is in reality the total supply, including waste and unused food products.
Affects: The words in the report and the visualizations
Checked: Datasets

## D6: FAO Elements to keep or drop

Options: 21 elements per item
        1. Per capita: #645 (kg), #664 (kcal), #674 (protein), #684 (fat) (kg/cap/yr, the others per day)
        2. The same as absolute totals: #5142 (Food), #661 (kcal), #671 (protein), #681 (fat) (1000 t, million kcal, t). They are redundant, because per capita * population gives them back.
        3. Supply chain (balance), 12 elements in 1000 t: Production, Import, Export, Stock Variation, Domestic supply, Feed, Seed, Losses, Processing, Other uses, Tourist consumption, Residuals.
        4. Population, #511 (1000 No)
Choice: 1 + 4
Reason: Minimize the final filtered and preprocessed dataset that we use while allowing us to answer all research questions.
Affects: What we can analyze. We drop the families 2 and 3, so these elements are no longer available for the task.
Checked: the 01-aw-all-raw.ipynb notebook has two outputs using `elements_and_unit_groups` and `FOOD_ELEMENTS`, which are the measurement of this ADR.

## D7: Measurements (kg/year, g/day, protein, fat, kcal, ...)

Options: Decide per visualization | Normalize to one measurement for everything | Show several measurements | Drop some
Choice: Decide per visualization and keep several measurements
Reason: These things can be chosen as late as possible, allowing us to have more flexibility and less cognitive burden right now,
        but also we should keep several measurements because some of them mean mass (kg) while others mean energy (kcal), which
        are not easily convertable to the other.
Affects: Visualization Correctness, Amount of Effort and nothing changes in the dataset.
Checked: Same as D6

## D8: Population

Options: Take the FAO population counts as is | multiply by *1000 to get individual people count
Choice: Multiply by 1000
Reason: "Population" intuitively more likely reads like "Persons".
Affects: The labels in the report and the visualization, no other real effects.
Checked: FAO states that the population column is 1000 No as Unit.

## D9: How do we treat Zeros and NaNs?

Options: 1. For the Zeros: Treat 0 as a measured value 0 | Treat 0 as NaN
         2. For the NaNs: Drop the entire row | Draw visualization plotting only where data is available and accept gaps
Choice: 0 are measured real values, not NaN. NaN rows will not be dropped except the entire row consists only of NaN.
Reason: Dropping the entire row where only a few columns have NaN would throw away good data and reduce our visualization completeness and variety.
        Zeros are also good data that should be visualized too.
Affects: Visualization Correctness and Completeness.
Checked: https://openknowledge.fao.org/server/api/core/bitstreams/28cfd24e-81a9-4ebc-b2b5-4095fe5b1dab/content/cc8166en.html is from FAO which states:
         "• A blank means that data are not available or that aggregates cannot be calculated because of missing data for the years shown.
          • 0 or 0.0 means zero or a number that is small enough to round to zero at the displayed number of decimal places"

## 