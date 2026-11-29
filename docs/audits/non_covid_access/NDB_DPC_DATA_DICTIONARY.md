# NDB/DPC staging data dictionary

Status: provisional; analysis_ready=false. Do not pool across editions without definition review.

source/member/sheet: original workbook provenance.
edition_year: publication dataset edition; reference_year: statistical year candidate, not verified.
row/column: original one-based cell coordinates.
facility_id/serial/facility_name: original facility identifiers; longitudinal linkage unverified.
disease_code/disease_name/surgery/hospital_group/mdc: source classification labels.
metric/unit_candidate: provisional measure and unit; ratios must not be interpreted as percentages without source confirmation.
raw_json: original cell value; status: numeric, blank, symbol_or_text. Never impute suppression as zero.
reprint: candidate flag; do not sum reprints with totals.
analysis_ready: false pending semantic and licensing review.

Source: https://www.mhlw.go.jp/stf/shingi/shingi-chuo_128164.html and https://www.mhlw.go.jp/stf/seisakunitsuite/bunya/0000177182.html
