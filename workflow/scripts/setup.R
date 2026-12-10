
library.path <- Sys.getenv("R_LIBS_USER")
if (!nzchar(library.path)) {
  stop("R_LIBS_USER is not set; check [activation.env] in pixi.toml")
}
dir.create(library.path, recursive = TRUE, showWarnings = FALSE)
.libPaths(c(library.path, .libPaths()))


options(repos = c(CRAN = "https://cloud.r-project.org"))
for (p in c("BiocManager", "remotes","xml2")) {
  if (!requireNamespace(p, quietly = TRUE)) {
    install.packages(p, lib = library.path)
  }
}


options(repos = BiocManager::repositories())

remotes::install_github(
  paste0("bhklab/PharmacoGx@", Sys.getenv("PHARMACOGX_REF", "devel")),
  lib = library.path,
  dependencies = c("Depends", "Imports", "LinkingTo"),
  upgrade = "never",
  build_vignettes = FALSE
)

remotes::install_github(
  "bhklab/AnnotationGx",
  lib = library.path,
  build_manual = FALSE,
  build_vignettes = FALSE,
  upgrade = "never"
)



remotes::install_github(
  'saezlab/decoupleR',
  lib = library.path,
  dependencies = c("Depends", "Imports"),
  upgrade = "never",
  build_vignettes = FALSE
)
  

remotes::install_github(
  "saezlab/progeny",
  lib = library.path,
  dependencies = c("Depends", "Imports"),
  upgrade = "never",
  build_vignettes = FALSE
)