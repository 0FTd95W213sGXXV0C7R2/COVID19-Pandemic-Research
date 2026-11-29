# Adoption decision supplement
Source: https://github.com/OxCGRT/covid-policy-dataset/blob/main/documentation_and_codebook.md
Existing registry remains authoritative except for the following explicit restrictions. The 16 C/E/H ordinal fields are eligible for descriptive national analysis; V fields are conditional, missing values must remain missing, age bands are categorical, and V4 is not evidence of absence on missing dates. Official semantic verification is not independently reproduced in this run. No causal inference. Fiscal and epidemiological exclusions remain unchanged. Python execution remains pending.

## Recorded domain audits
```csv
field,allowed,missing,invalid
C1M_School closing,0..3,0,0
C2M_Workplace closing,0..3,0,0
C3M_Cancel public events,0..2,0,0
C4M_Restrictions on gatherings,0..4,0,0
C5M_Close public transport,0..2,0,0
C6M_Stay at home requirements,0..3,0,0
C7M_Restrictions on internal movement,0..2,0,0
C8EV_International travel controls,0..4,0,0
E1_Income support,0..2,0,0
E2_Debt/contract relief,0..2,0,0
H1_Public information campaigns,0..2,0,0
H2_Testing policy,0..3,0,0
H3_Contact tracing,0..2,0,0
H6M_Facial Coverings,0..4,0,0
H7_Vaccination policy,0..5,0,0
H8M_Protection of elderly people,0..3,0,0

field,allowed,missing,invalid
V1_Vaccine Prioritisation (summary),0..2,0,0
V2A_Vaccine Availability (summary),0..3,0,0
V2B_Vaccine age eligibility/availability age floor (general population summary),age bands or 0,467,0
V2C_Vaccine age eligibility/availability age floor (at risk summary),age bands or 0,467,0
V2D_Medically/ clinically vulnerable (Non-elderly),0..2,413,0
V2E_Education,0..2,413,0
V2F_Frontline workers  (non healthcare),0..2,413,0
V2G_Frontline workers  (healthcare),0..2,413,0
V3_Vaccine Financial Support (summary),0..5,0,0
V4_Mandatory Vaccination (summary),0..1,751,0

```

## 2026-11-29 22:22:38 JST — closeout update
Python reproduction completed successfully; see p01_python_reproduction_20261129.md. Vaccine semantic review recorded in p01_vaccine_semantic_closeout.md (3337 missing, 7623 nonmissing). Conditional national descriptive use only; fiscal exclusions and epidemiological holds remain. No statistical analysis authorized. Local implementation and policy effectiveness are not validated. Historical pending statements above superseded only to this extent.
