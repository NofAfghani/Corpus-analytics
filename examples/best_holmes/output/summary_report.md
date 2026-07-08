# Corpus analytics - Papers citing Best & Holmes (2010)

Input file: `examples\best_holmes\data\scopus_export_Jul 6-2026.csv`  |  Papers analysed: **371**

## Screening
- Flagged as likely relevant: **11** (3%)

## Category classification (first pass, rule-based)
- unclassified: 125 (34%)
- relational: 118 (32%)
- systemic: 68 (18%)
- linear: 34 (9%)
- mixed: 26 (7%)

> Note: labels are keyword-heuristic only and should be verified
> manually before use.

## Concept-cluster coverage
- A_s4p_interface: present in 9% of papers
- B_systemic: present in 24% of papers
- C_learning: present in 11% of papers
- D_conditions: present in 14% of papers

## Most-cited papers in the corpus (snowballing candidates)
- (570 citations, 2011) 10.2105/AJPH.2011.300193
- (434 citations, 2015) 10.1016/j.ocecoaman.2015.05.002
- (405 citations, 2012) 10.1111/j.1468-0009.2012.00670.x
- (362 citations, 2016) 10.1111/puar.12475
- (349 citations, 2015) 10.1136/bmjopen-2015-009002
- (302 citations, 2016) 10.1016/j.jenvman.2016.09.038
- (294 citations, 2013) 10.1017/S037689291200029X
- (245 citations, 2017) 10.3390/su9050706
- (244 citations, 2014) 10.1007/s10531-013-0607-0
- (207 citations, 2015) 10.1093/reseval/rvv016

## Files produced
- corpus_enriched.csv - full corpus with scores, labels, topics
- topics_top_terms.txt - topic model term lists
- keyword_edges.csv - co-occurrence edge list (VOSviewer/Gephi ready)
- keyword_category_association.csv - author keywords per category (with lift)
- PNG charts: papers_per_year, top_sources, model_distribution,
  keyword_cooccurrence, term_trends, topics_overview