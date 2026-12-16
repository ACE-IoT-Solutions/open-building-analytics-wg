dput(R.version)
namespace <- asNamespace("openbuildinganalytics")
get(".oba_assert_package",namespace)("/work/positive-fixture")
for(i in 1:28) {
 id <- sprintf("apar.r%02d",i); card <- openbuildinganalytics::oba_describe(id)
 stopifnot(identical(card$id,id), card$pipeline$apar$ruleNumber==i,
  identical(card$pipeline$apar$policyId,"oba-apar-table-v1"),
  identical(card$implementations$r$status,"implemented"),
  identical(card$implementations$r$path,"packages/r/R/apar-api.R"))
}
stopifnot(length(openbuildinganalytics::oba_rules())==59L)
cat("PASS actual installed source/card/helper custody,28 physical APAR cards,59 native IDs\n")
