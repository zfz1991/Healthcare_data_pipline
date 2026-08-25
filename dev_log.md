8-24-2026
- Writing scripts to verify the primary keys of the claim files and potential claim-level and line-level attributes.
- Found potential duplicates in the files which differ only by the claim line numbers. (**⚠️Action needed in transformation**)
- Completed most of the exploratory data analysis:
    - Verified claim_id, claim_line as the primary key which can be used to define relational database
    - Identified potential claim level and line level attributes (**should also consider code book for selecting actual attributes for each table**)

8-17-2026
- Inspect the structure of the files. Examine the codebook and understand the columns in the tables.

8-14-2026
- Download cms data directly as zip or cvs files from cms website. These are synthetic data.
- Only downloaded beneficiary, carrier, inpatient and outpatient datasets. Thess are all claims related.
- Build the initial structure of the project
