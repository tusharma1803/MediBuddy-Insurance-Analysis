# MediBuddy | Capstone project

## Open in Power BI Desktop
1. Extract the whole ZIP. Keep the .Report and .SemanticModel folders beside MediBuddy.pbip.
2. Open MediBuddy.pbip in a recent Windows Power BI Desktop. Enable Power BI Project and enhanced report format preview features if required by your version.
3. Select Home > Refresh to populate the embedded import tables. No original file path is required.
4. File > Save as > Power BI Desktop file (.pbix) if your submission requires PBIX.

This PBIP is generated from public Microsoft file-format documentation; Power BI Desktop is unavailable in this environment, so opening/rendering it has not been tested. If Desktop rejects the project, import the four CSV files using Get Data > Text/CSV, create the measures below and use the page plan.

## Answers to assignment
1. Gender: average charges female INR 12,569.58 and male INR 13,956.75; medians are similar. Do not use gender alone as a policy restriction.
2. Mean charge INR 13,270.42; median INR 9,382.03; total INR 17,755,824.99. Currency follows source label, not an independently verified currency conversion.
3. Southeast has the highest average (14,735.41), southwest the lowest (12,346.94). Geographic pricing is not justified by these raw averages alone; adjust for risk mix and verify geographic definitions.
4. Means increase from 0 to 3 dependents, then decline; groups of 4 and 5 contain only 25 and 18 records. No monotonic relationship.
5. Obese BMI group mean 15,552.34 vs normal 10,409.34; BMI Spearman correlation 0.119. Examine smoking interaction; association is not causation.
6. Smokers average 32,050.23 vs non-smokers 8,434.27 (3.80x). Strong predictive association.
7. Age averages rise from 9,182.49 (18-29) to 21,248.02 (60+); age is informative, not a basis for automatic denial.
8. BMI alone should not determine discounts. Consider voluntary wellness incentives, clinical evidence, fairness and applicable rules; validate before deployment.

## ML
80/20 split (1,070 train, 268 test), random_state=42, five-fold shuffled CV on training only. Ridge, Random Forest, Gradient Boosting and mean baseline. Preprocessing within CV pipeline. Winner by lowest CV RMSE: Random forest. Test R2 0.8748, RMSE 4,408.78, MAE 2,563.79. Gradient boosting has a slightly better test score but selection was made before looking at test results. R2 is explained variance, not prediction accuracy. No causal, actuarial, fairness or prospective validation; educational model only.

## DAX measures
- `Policy Count = COUNTROWS(Policies)`
- `Average Charge = AVERAGE(Policies[charges])`
- `Total Charges = SUM(Policies[charges])`
- `Median Charge = MEDIAN(Policies[charges])`
- `Smoker Share = DIVIDE(CALCULATE([Policy Count], Policies[smoker] = "yes"), [Policy Count])`
- `Average BMI = AVERAGE(Policies[bmi])`

## Source
Provided assignment and two Excel files. Joined on Policy no. (one-to-one, all matched), not charges as suggested by workflow. No missing values. Region labels are not geocoded because country is unspecified.

## Repair notes
Renamed the policy-count measure to avoid a table-name collision, and split embedded base64 data into shorter Power Query literals. This is a compatibility repair, not a verified Desktop launch. If the shortcut fails, open MediBuddy.Report/definition.pbir from Power BI Desktop. Send the exact error if it still fails.
