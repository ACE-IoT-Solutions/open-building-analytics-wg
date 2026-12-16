# Match the shared corpus's frozen FCU dependencies without evaluating a rule.
unitary_authority_paths <- function(root) {
  helper <- file.path(root, "conformance/unitary_fcu.py")
  if (!file.exists(helper)) return(character())
  checked <- function(relative, expected) {
    path <- file.path(root, relative)
    if (!file.exists(path) || digest::digest(file = path, algo = "sha256") != expected) {
      stop(paste("FCU authority checksum mismatch:", relative))
    }
    path
  }
  inventory <- checked(
    "conformance/_generated/unitary_fcu_authority.json",
    "2f0c339cdeffc85b758475bd1b5a07261be2b2fc437fdda0cb97b1b6aa5a5384"
  )
  paths <- c(helper, inventory)
  pins <- jsonlite::fromJSON(inventory, simplifyVector = FALSE)$pins
  for (name in names(pins)) paths <- c(paths, checked(name, pins[[name]]))
  scoped <- file.path(root, "conformance/unitary_fcu_scoped.py")
  if (file.exists(scoped)) {
    inventory <- checked(
      "conformance/_generated/unitary_fcu_scoped_authority.json",
      "d93cd84d5a21b72d97c71ebbd767ad3cbed9c40e9c3100cbaada39623a459e01"
    )
    paths <- c(paths, scoped, inventory)
    pins <- jsonlite::fromJSON(inventory, simplifyVector = FALSE)
    for (name in names(pins)) paths <- c(paths, checked(name, pins[[name]]))
  }
  paths
}
