In 1970, in 40 of today's countries, a woman could not open a bank account the way a man could. Belgium, Portugal and Spain were among them. By 2025 there were seven. This dataset answers 35 yes-or-no questions about women's rights in law, from passports to equal pay, for 190 countries and territories. It comes from the World Bank's Women, Business and the Law project.

Updated annually, after the World Bank's spring edition. It covers every year from 1970 to 2023, plus 2025.

## What stands out

- **Domestic violence laws went from none to 166.** The first counted is Ireland's act of 1981. By the World Bank's count, the 24 places without one include Russia, Estonia, Iraq and Tanzania.
- **Fourteen countries answer yes to all 35 questions.** They are Canada and 13 members of the European Union. Belgium was the first, in 2010.
- **Afghanistan is the only place that scores lower than in 1970.** It has 3 points out of 100, against 26 then, but don't lean on the size of the fall: the World Bank recently corrected ten of its answers and has not corrected the same answers for earlier years. The average for all 190 has risen from 46 to 78, fastest in the 2000s.
- **Travel abroad has not improved.** In 11 places a woman can't leave the country in the same way as a man, as many as in 1970. Ten of them are the same.
- **Some rights were taken away recently.** Of 50 changes in law between 2023 and 2025, six went against women. Three were in the United Arab Emirates, on where to live, travel abroad and obeying a husband.

## Data

- `data/summary.csv`: one row per country, with the score in 1970, the latest score and the change. Start here.
- `data/scores.csv`: one row per country and year, with the overall score and the eight topic scores, 0 to 100.
- `data/answers.csv`: one row per country and year, with the 35 answers as true (yes) or false (no), plus days of paid maternity, paternity and parental leave.
- `data/questions.csv`: what each answer column asks, in the World Bank's words. A yes always counts in women's favour.
- `data/totals.csv`: how many countries answer yes to each question, by year.
- `data/changes.csv`: the 93 answers that changed between 2023 and 2025, marked as a new law or a correction.

## Caveats

- **This is the law on the books, not daily life.** A yes doesn't mean the law is enforced. Customary law counts only where it is written into statute.
- **It describes one kind of woman in one city.** The World Bank answers for a woman living in the main business city, under the rules that apply to the largest group. State laws elsewhere and rules for minorities can differ.
- **`year` is the year the laws describe.** The World Bank labels its data by report year, one later: its 2024 report is 2023 here. A new law often shows up the year after it was passed, as Ireland's does.
- **There is no 2024.** The World Bank's full history stops at 2023. It has since added one more year with the same method, 2025.
- **Some 2025 differences are corrections, not new laws.** The World Bank changed 43 answers it now thinks were wrong, but has not reissued the earlier years. Ten are for Afghanistan, whose score drops from 32 to 3. For any one question in the charts, the effect is two countries at most.
- **Scores differ from the World Bank's latest headline ones.** Those use a newer index, with safety and childcare added. This dataset uses only the older "1.0" index, the one that goes back to 1970.
- **The list is today's, and not all 190 are UN members.** Many places were colonies or part of a larger state in 1970. Hong Kong, Kosovo, Puerto Rico, Taiwan, and West Bank and Gaza are in; eight UN members, such as Cuba and North Korea, are not.

For women in politics, see [women in national parliaments](https://datahub.io/core/women-in-parliament).

## Source and licence

Source: The World Bank: [Women, Business and the Law](https://wbl.worldbank.org/en/data/download-data): World Bank. Two files are used: the [historical panel](https://wbl.worldbank.org/content/dam/sites/wbl/documents/2024/WBL2024-1-0-Historical-Panel-Data.xlsx) of March 2024 and the [2026 edition recalculated with the 1.0 method](https://wbl.worldbank.org/content/dam/sites/wbl/documents/2026/2026-02-26-WBL-2026-1-0-Scores-Values_F.xlsx) of February 2026. Both are in [`archive/`](https://github.com/datasets/women-legal-rights/tree/main/archive); the panel also names the law behind each answer.

Licence: CC BY 4.0. The World Bank's [terms for datasets](https://www.worldbank.org/ext/en/legal/terms-conditions/datasets) say: "Unless specifically labeled otherwise, these Datasets are provided to you under a Creative Commons Attribution 4.0 International License (CC BY 4.0), with the additional terms below." Those cover how to give credit and settle disputes; the credit requirement must be passed on when you share the data. The download page names no licence of its own; the World Bank's World Development Indicators label this index "CC BY-4.0". Reshaped by DataHub, with the counts worked out here; the World Bank does not endorse this copy.

## Upkeep

Living: a [GitHub Actions workflow](https://github.com/datasets/women-legal-rights/blob/main/.github/workflows/update.yml) checks the World Bank's download page in March, April and September, and stops if the questions or countries change. A new year appears only if the World Bank keeps updating the 1.0 index. To refresh by hand, run `scripts/fetch.py` and then `scripts/build.py` (Python 3, standard library only).
