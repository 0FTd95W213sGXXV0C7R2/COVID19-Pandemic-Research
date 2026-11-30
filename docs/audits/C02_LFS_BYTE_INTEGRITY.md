# LFS byte integrity
2026-11-30T10:10:26 JST
Local git blob SHA1 calculated from actual bytes and compared to freshly fetched main blob IDs:
labor_adjusted_monthly.csv: 42bca475d7ec991299c8c6134457a3469ca5709f match=true
labor_original_monthly.csv: 7f538cf479a5264ee5baf91fac9835216fdf5ce4 match=true
labor_cell_flags.csv: 1eac3927cf7b6f4741b781a54331b36f7e540a7b match=true
Local SHA256 respectively: 714879717e47ef088144cb748e442a7aada53b1c0956134d56d82ef42f40c27b; ab03406db1e58179c948c7ff27225836a2ead3ec0c2dee7cb47acae86ea7eee0; e5dcc5d429b90090589c27cbfe2bb6cd66e18a051ce83402134a45567ac6561d.
Actual local verify_lfs.py rerun: 15930 adjusted and 11826 original cells, zero mismatches. Header/footer warning persists. Source https://www.e-stat.go.jp/stat-search/files?stat_infid=000031831358 . Git blob identity confirmed; remote SHA256 not separately computed. No new acquisition or adoption. C05 binary XLS independent read blocked by absent xlrd and python_calamine. No analysis.
