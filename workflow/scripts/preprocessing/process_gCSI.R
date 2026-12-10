suppressWarnings(library(PharmacoGx))
suppressWarnings(library(dplyr))
suppressWarnings(library(tidyr))
suppressWarnings(library(yaml))

### TODO: edit this to be drug specific


rawdata <- Sys.getenv("RAWDATA")
procdata <- Sys.getenv("PROCDATA")
config <- read_yaml(file.path(Sys.getenv("CONFIG"),"preprocess.yaml"))

config <- config$PSETS$GCSI

liquid.tumor.types <- c("Myeloid","Lymphoid") # We will 

dir <- config$dir
file = paste0(config$name,config$ext)

PSet.file <- file.path(rawdata,"PSETS",file)


ps <- readRDS(PSet.file)
ps <- updateObject(ps)
ccl.stem <- "EGAN"


drug.data <- as.data.frame(drugInfo(ps))%>% select(treatmentid,smiles)
rownames(drug.data) <- NULL

drug.names <- drug.data %>% pull(treatmentid) %>% unique()


## Put the CCL metadata into a data frame
ccl.info <- as.data.frame(sampleInfo(ps))

liquid.ccls <- ccl.info %>% 
		filter(tissueid %in% liquid.tumor.types) %>% 
		pull(Cellosaurus.Accession.id)


solid.ccls <- ccl.info %>%
		filter(!tissueid %in% liquid.tumor.types) %>%
		pull(Cellosaurus.Accession.id)

all.ccls <- ccl.info %>% pull(Cellosaurus.Accession.id)

all.ccl.sampleids <- ccl.info %>%pull(sampleid)
solid.sampleids <- ccl.info %>%
		filter(!tissueid %in% liquid.tumor.types) %>%
        pull(sampleid)



ccl.info <- ccl.info %>%
		select(sampleid, Cellosaurus.Accession.id,  tissueid)


experiment.info <- as.data.frame(treatmentResponse(ps)$info)

experiment.info <- experiment.info %>% filter(sampleid %in% all.ccl.sampleids)

response.vars <- treatmentResponse(ps)$profiles %>% 
    select(aac_recomputed) %>% 
    drop_na()

responses <- merge(experiment.info,response.vars, by=0) %>% 
		select(sampleid, treatmentid, aac_recomputed) %>% 
		group_by(sampleid,treatmentid) %>%
		summarize(aac = mean(aac_recomputed))

responses <- merge(responses, ccl.info,by="sampleid") %>% select(Cellosaurus.Accession.id,treatmentid, aac)
colnames(responses) <-c("Cell Line",'Drug','AAC')

expression <- molecularProfiles(ps)$Kallisto_0.46.1.rnaseq

## get meta data about the measured genes for filtering
gene.info <- as.data.frame(rowData(expression)) %>% 
    select(gene_name) 

all.genes <- as.vector(gene.info$gene_name) %>% unique()

protein.coding.genes <- as.data.frame(rowData(expression)) %>%
		filter(gene_type == 'protein_coding') %>%
		select(gene_name)

pc.gene.list <- as.vector(protein.coding.genes$gene_name) %>% unique()

expression.data <- merge(protein.coding.genes, as.data.frame(assay(expression)), by=0)%>%
		select(-Row.names) %>%
		group_by(gene_name) %>% 
		summarise_at(vars(matches(ccl.stem)),median)
keep.ccls <- as.data.frame(colData(expression)) %>%	
			filter(sampleid %in% solid.sampleids) %>% 
			select(sampleid)

colnames(keep.ccls)<-c("Cell_line")
	
expression.data <- expression.data %>% 
    as.data.frame() %>% 
    tibble::column_to_rownames("gene_name") %>% t()

expression.data <- keep.ccls %>% 
		select(Cell_line) %>% 
		merge(expression.data, by=0) %>% 
		select(-Row.names) %>% 
		group_by(Cell_line) %>% 
		summarize_all(median) %>%
		as.data.frame()


expression.data <- merge(expression.data,ccl.info,by.x="Cell_line",by.y="sampleid") %>%
    select(-c(Cell_line, tissueid)) %>% select(Cellosaurus.Accession.id,everything())

colnames(expression.data)[1] <- "Cell Line"
write.csv(expression.data,paste0(procdata, "/gcsi_expression.csv"),row.names=FALSE)
stop()




# ccl.info <- as.data.frame(sampleInfo(ps))



# response.vars <- treatmentResponse(ps)$profiles %>% 
# 		select(aac_recomputed) %>% 
# 		drop_na()

# experiment.info <- as.data.frame(treatmentResponse(ps)$info)
# # experiment.info <- experiment.info %>% filter(treatmentid =='Erlotinib')        


# responses <- merge(experiment.info,response.vars, by=0) %>% 
# 		select(sampleid, treatmentid, aac_recomputed) %>% 
# 		group_by(sampleid,treatmentid) %>%
# 		summarize(aac = mean(aac_recomputed))

# responses <- merge(responses, ccl.info,by="sampleid") %>% select(Cellosaurus.Accession.id,treatmentid, aac)
	
# 	## Rename the response data frame columns and write it
# colnames(responses) <-c("Cell Line",'Drug','AAC')
# write.csv(as.data.frame(responses),file.path(procdata,"responses.csv"),row.names=FALSE)
	


# all.ccls <- ccl.info %>% pull(Cellosaurus.Accession.id)

# all.ccl.sampleids <- ccl.info %>%pull(sampleid)

# solid.ccl.sampleids <- ccl.info %>%
# 		filter(!tissueid %in% liquid.tumor.types) %>%
# 		pull(sampleid)




# expression <- molecularProfiles(ps)$Kallisto_0.46.1.rnaseq
# keep.ccls <- as.data.frame(colData(expression)) %>%	
# 			filter(sampleid %in% solid.ccl.sampleids) %>% 
# 			select(sampleid)

# colnames(keep.ccls)<-c("Cell_line")
# print(keep.ccls)




# protein.coding.genes <- as.data.frame(rowData(expression)) %>%
# 		filter(gene_type == 'protein_coding') %>%
# 		select(gene_name)

# pc.gene.list <- as.vector(protein.coding.genes$gene_name) %>% unique()

# expression.data <- merge(protein.coding.genes, as.data.frame(assay(expression)), by=0)%>%
# 		select(-Row.names) %>%
# 		group_by(gene_name) %>% 
# 		summarise_at(vars(matches(ccl.stem)),median)

# expression.data <- expression.data %>% 
# 		as.data.frame() %>% 
# 		tibble::column_to_rownames("gene_name") %>% t()



# expression.data <- keep.ccls %>% 
# 		select(Cell_line) %>% 
# 		merge(expression.data, by=0) %>% 
# 		select(-Row.names) %>% 
# 		group_by(Cell_line) %>% 
# 		summarize_all(median) %>%
# 		as.data.frame()




# 	expression.data <- merge(expression.data,ccl.info,by.x="Cell_line",by.y="sampleid") %>%
# 		select(-c(Cell_line, tissueid)) %>% select(Cellosaurus.Accession.id,everything())
	

	
# 	print(head(expression.data))
#     stop()








# # # gCSI = c("PSet_gCSI2019.rds","EGAN"),

