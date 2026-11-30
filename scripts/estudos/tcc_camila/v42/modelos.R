# Análises exploratórias do mandato v4.2 a partir de estratos certificados.
args <- commandArgs(trailingOnly = TRUE)
stopifnot(length(args) %in% 1:2)
kitagawa_v432 <- length(args) == 2L
if (kitagawa_v432) stopifnot(args[[2]] == "--kitagawa-v432")
base <- args[[1]]
read_input <- function(n) read.csv(file.path(base,n), encoding="UTF-8", check.names=FALSE)
save_table <- function(x,n) write.csv(x,file.path(base,n),row.names=FALSE,na="",fileEncoding="UTF-8")
alpha <- 0.05
reg <- c("Central","Metropolitana","Norte","Sul")
dat <- read_input("INSUMO_ESTRATOS.csv")
ser <- read_input("INSUMO_SERIES.csv")
w <- read_input("INSUMO_PESOS.csv")
flow <- read_input("INSUMO_FLUXOS.csv")
od <- read_input("INSUMO_DESTINOS.csv")
stopifnot(nrow(read_input("VIABILIDADE_ESTATISTICA.csv")) > 15)
out <- list(); diag <- list(); sens <- list(); skip <- list()
res <- function(id, metodo, alvo, medida, valor, inf=NA, sup=NA, p=NA, status="Exploratório",nota="") {
  out[[length(out)+1L]] <<- data.frame(id,metodo,alvo,medida,valor,inf,sup,p,status,nota)
}
check_diag <- function(id,n,disp=NA,acf=NA,cook=NA,rho=NA,note="") {
  diag[[length(diag)+1L]] <<- data.frame(id,n,dispersao=disp,acf1=acf,cook_max=cook,rho=rho,nota=note)
}
check_sens <- function(id,scenario,measure,value) {
  sens[[length(sens)+1L]] <<- data.frame(id,cenario=scenario,medida=measure,valor=value)
}
not_run <- function(id,method,reason) {
  skip[[length(skip)+1L]] <<- data.frame(id,metodo=method,motivo=reason)
}
lag_cor <- function(x) {
  if (length(x)<4L || sd(x)==0) NA_real_ else cor(head(x,-1L),tail(x,-1L))
}
annual <- function(beta) 100*expm1(beta)
stopifnot(abs(annual(log(1.02))-2)<1e-12)
for (system in c("SIM","SIH")) {
  for (scenario in if (system=="SIM") c("T","sexo") else "T") {
    keep <- if (scenario=="T") dat$sexo=="T" else dat$sexo %in% c("1","2")
    a <- dat[dat$sistema==system & dat$territorio %in% reg & dat$idade_inicio>=0 & keep,]
    idbase <- paste(system,scenario,sep="-")
    if (anyNA(a$habitantes) || any(a$habitantes<=0) || anyNA(a$eventos)) {
      not_run(idbase,"Contagem","Estratos sem exposição ou eventos confirmados");next
    }
    a <- a[order(a$territorio,a$sexo,a$idade_inicio,a$ano),]
    a$t <- a$ano-2014L
    stopifnot(nrow(a)==4L*11L*17L*ifelse(scenario=="T",1L,2L))
    formula <- if (scenario=="T") eventos~t+factor(territorio)+factor(idade_inicio)+offset(log(habitantes)) else
      eventos~t+factor(territorio)+factor(idade_inicio)+factor(sexo)+offset(log(habitantes))
    pois <- glm(formula,data=a,family=poisson())
    disp <- sum(residuals(pois,type="pearson")^2)/df.residual(pois)
    fits <- list(Poisson=pois)
    if (disp>1.2) {
      fits[["Quasi-Poisson"]] <- glm(formula,data=a,family=quasipoisson())
      if (requireNamespace("MASS",quietly=TRUE)) {
        g <- tryCatch(MASS::glm.nb(formula,data=a,control=glm.control(maxit=100)),error=function(e)e)
        if (inherits(g,"error") || !isTRUE(g$converged) || !is.finite(g$theta) || g$theta<=0 || !is.null(g$th.warn)) {
          not_run(idbase,"Binomial negativa","Ajuste sem convergência ou parâmetro de dispersão não confiável")
        } else fits[["Binomial negativa"]] <- g
      } else not_run(idbase,"Binomial negativa","MASS não encontrado")
    } else for (m in c("Quasi-Poisson","Binomial negativa")) not_run(idbase,m,"Sem evidência de sobredispersão na regra pré-especificada")
    for (nm in names(fits)) {
      fit <- fits[[nm]]; st <- coef(summary(fit))["t",]
      pear <- residuals(fit,type="pearson")
      diaglag <- vapply(split(pear,interaction(a$territorio,a$idade_inicio,a$sexo)),lag_cor,numeric(1))
      influence <- cooks.distance(fit)
      id <- paste(idbase,nm,sep="-")
      critical <- if (nm=="Quasi-Poisson") qt(.975,df.residual(fit)) else qnorm(.975)
      res(id,nm,idbase,"variação percentual anual condicional",annual(st[1]),annual(st[1]-critical*st[2]),annual(st[1]+critical*st[2]),st[4],nota="IC e p nominais; não acomodam dependência longitudinal entre células ou territórios.")
      check_diag(id,nrow(a),sum(pear^2)/df.residual(fit),median(diaglag,na.rm=TRUE),max(influence),note=paste("Lag 1 mediano por estrato; Cook máximo; maior Cook ano",a$ano[which.max(influence)],
            if (inherits(fit,"negbin")) paste("; theta",format(fit$theta)) else "",
            if (nm!="Quasi-Poisson") paste("; AIC",format(AIC(fit))) else "; AIC não definido para quasi"))
      use <- a[!a$ano %in% c(2020L,2021L),]
      sub <- if (inherits(fit,"negbin")) tryCatch(MASS::glm.nb(formula,data=use),error=function(e)NULL) else glm(formula,data=use,family=family(fit))
      if (!is.null(sub) && isTRUE(sub$converged) && is.null(sub$th.warn)) check_sens(id,"sem 2020–2021","variação percentual anual condicional",annual(coef(sub)[["t"]]))
      else check_sens(id,"sem 2020–2021; ajuste instável","variação percentual anual condicional",NA_real_)
    }
  }
}

# IC gama de Fay–Feuer para taxa diretamente padronizada; qgamma usa escala e não taxa.
gamma_dsr <- function(d,p,weights,a=.05) {
  stopifnot(length(d)==length(p),length(p)==length(weights),all(d>=0),all(p>0),abs(sum(weights)-1)<1e-10)
  x <- weights/p; y <- sum(x*d); v <- sum(x^2*d); xm <- max(x)
  lo <- if (y==0) 0 else qgamma(a/2L,shape=y*y/v,scale=v/y)
  yp <- y+xm; vp <- v+xm*xm
  up <- qgamma(1-a/2L,shape=yp*yp/vp,scale=vp/yp)
  c(est=y,lo=lo,hi=up)*1e5
}
# Exposições proporcionais aos pesos: intervalo coincide com o exato de Poisson.
g <- gamma_dsr(c(2,3), c(50,50),c(.5,.5))
stopifnot(max(abs(g[c("lo","hi")]-poisson.test(5,T=100)$conf.int*1e5))<1e-8)
stopifnot(gamma_dsr(c(0,0), c(50,50),c(.5,.5))[["lo"]]==0)
ages <- function(s,year,zones) {
  a <- dat[ dat$sistema==s & dat$ano==year & dat$territorio %in% zones & dat$sexo=="T" & dat$idade_inicio>=0,]
  stopifnot(nrow(a)==17L*length(zones),all(a$habitantes>0),!anyNA(a$eventos))
  aggregate(cbind(eventos,habitantes)~idade_inicio,data=a,sum)
}
for (s in c("SIM","SIH")) for (y in c(2014L,2024L)) for (censo in c(2022L,2010L)) {
  b <- ages(s,y,"Norte"); a <- ages(s,y,setdiff(reg,"Norte"))
  weights <- w[w$censo==censo,]; ww <- weights$peso_todas[match(a$idade_inicio,weights$idade_inicio)]
  stopifnot(identical(a$idade_inicio,b$idade_inicio))
  dd <- gamma_dsr(b$eventos,b$habitantes,ww); cc <- gamma_dsr(a$eventos,a$habitantes,ww)
  joint_n <- gamma_dsr(b$eventos,b$habitantes,ww,alpha/2); joint_c <- gamma_dsr(a$eventos,a$habitantes,ww,alpha/2)
  id <- paste(s,"DSR",y,censo,sep="-")
  for (k in c("Norte","Demais regiões conhecidas")) {
    vals <- if (k=="Norte") dd else cc
    res(id,"Fay–Feuer",k,"taxa por 100 mil",vals[1],vals[2],vals[3],nota="IC gama 95% condicionado a contagens Poisson independentes por idade e população fixa.")
  }
  res(id,"Fay–Feuer + Bonferroni","Norte vs demais regiões conhecidas","diferença por 100 mil",dd[1]-cc[1],joint_n[2]-joint_c[3],joint_n[3]-joint_c[2],nota="Intervalo por projeção de IC gama marginais de 97,5%; grupos territorialmente disjuntos.")
  res(id,"Fay–Feuer + Bonferroni","Norte vs demais regiões conhecidas","razão de taxas",dd[1]/cc[1],joint_n[2]/joint_c[3],if (joint_c[2]>0) joint_n[3]/joint_c[2] else NA,nota="Intervalo conservador sob os mesmos pressupostos condicionais.")
}
kit_data <- list(ES=c("ES","ES"),Norte=c("Norte","Norte"),Norte_demas=c("DEMAIS","Norte"))
kitrows <- list()
for (k in names(kit_data)) {
  z <- kit_data[[k]]; years <- if (k=="Norte_demas") c(2024,2024) else c(2014,2024)
  x <- ages("SIM",years[1],if (z[1]=="DEMAIS") setdiff(reg,"Norte") else z[1])
  y <- ages("SIM",years[2],z[2])
  stopifnot(identical(x$idade_inicio,y$idade_inicio))
  px <- x$habitantes/sum(x$habitantes);py<-y$habitantes/sum(y$habitantes)
  rx <- 1e5*x$eventos/x$habitantes;ry<-1e5*y$eventos/y$habitantes
  comp <- (py-px)*(rx+ry)/2;tar <- (ry-rx)*(px+py)/2
  delta <- sum(py*ry)-sum(px*rx);stopifnot(abs(sum(comp+tar)-delta)<1e-9)
  for (j in seq_along(comp)) kitrows[[length(kitrows)+1L]] <- data.frame(id=k,ano1=years[1],ano2=years[2],idade=if (kitagawa_v432) x$idade_inicio[j] else x$idade_inicio,comp=comp[j],taxa=tar[j])
  res(paste0("KIT-",k),"Kitagawa",k,"diferença bruta de taxa por 100 mil; idade conhecida",delta,status="Descritivo")
  res(paste0("KIT-",k),"Kitagawa",k,"componente de composição por 100 mil",sum(comp),status="Descritivo")
  res(paste0("KIT-",k),"Kitagawa",k,"componente de taxas específicas por 100 mil",sum(tar),status="Descritivo")
}
save_table(do.call(rbind,kitrows),"KITAGAWA_ESTRATOS.csv")

region_flow <- flow[flow$territorio %in% reg,]
flow_rows <- list()
for (i in seq_len(nrow(region_flow))) {
  x <- region_flow[i,]
  d <- od[od$ano==x$ano & od$regiao_res==x$territorio,]
  within <- sum(d$aih[d$uf_atendimento=="ES" & d$regiao_at==x$territorio],na.rm=TRUE)
  n <- sum(d$aih)
  ev <- sum(d$aih[d$uf_atendimento!="ES"])
  stopifnot(n==x$aih_residentes,ev==x$evasao_aih)
  od_uf <- aggregate(aih~uf_atendimento,data=d,sum)
  shares <- od_uf$aih/n
  outside <- od_uf[od_uf$uf_atendimento!="ES",]
  top <- if (nrow(outside)) outside[which.max(outside$aih),] else data.frame(uf_atendimento="",aih=0)
  flow_rows[[i]] <- data.frame(ano=x$ano,regiao=x$territorio,
    residentes=n,propria=within,retencao_pct=100*within/n,evasao=x$evasao_aih,evasao_pct=x$evasao_pct,
    atracao=x$atracao_aih,atendimento=x$atendimento,atracao_pct=x$atracao_pct,entre_regioes=x$interregional_es,
    hhi_uf=sum(shares^2),principal_uf_externa=top$uf_atendimento,fracao_evasao_destino=if(ev>0) top$aih/ev else NA_real_)
}
save_table(do.call(rbind,flow_rows),"FLUXOS_DESCRITIVOS.csv")

# Prais–Winsten estacionário. O primeiro ano recebe sqrt(1-rho²).
prais <- function(t,y) {
  stopifnot(all(diff(t)==1),all(is.finite(log(y))),all(y>0))
  Y <- log(y);X <- cbind(1,t)
  b <- lm.fit(X,Y)$coefficients;rho<-0
  for (i in seq_len(200L)) {
    r <- Y-drop(X%*%b);raw <- sum(head(r,-1)*tail(r,-1))/sum(head(r,-1)^2)
    if (!is.finite(raw) || abs(raw)>=1) return(NULL)
    xx<-rbind(sqrt(1-raw^2)*X[1,], X[-1,]-raw*X[-nrow(X),])
    yy<-c(sqrt(1-raw^2)*Y[1],tail(Y,-1)-raw*head(Y,-1))
    fit<-lm.fit(xx,yy); bnext<-fit$coefficients
    if (max(abs(c(bnext-b,raw-rho)))<1e-8) {
      se<-sqrt(sum(fit$residuals^2)/(length(y)-2)*solve(crossprod(xx))[2,2])
      return(list(beta=bnext[2],se=se,rho=raw,it=i,acf=lag_cor(fit$residuals)))
    }
    b<-bnext;rho<-raw
  }
  NULL
}
sen <- function(t,y) median(combn(seq_along(y),2,FUN=function(j) diff(y[j])/diff(t[j])))
stopifnot(abs(sen(1:11,seq(2,22,2))-2)<1e-12)
segment <- function(t,y) {
  use <- t[seq(4,length(t)-3)]
  base_fit<-lm(y~t)
  bic <- function(f,k) length(y)*log(sum(resid(f)^2)/length(y))+k*log(length(y))
  fits <- lapply(use,function(k) lm(y~t+I(pmax(0,t-k))))
  sc <- vapply(fits,bic,numeric(1),k=4)
  j<-which.min(sc)
  list(knot=if (sc[j]<bic(base_fit,2)) use[j] else NA_real_,base=bic(base_fit,2),delta=min(sc)-bic(base_fit,2),b=coef(fits[[j]]))
}
mk <- list()
for (territory in unique(ser$territorio)) for (indicator in unique(ser$indicador)) {
  a <- ser[ser$territorio==territory & ser$indicador==indicator,]
  a <- a[order(a$ano),];t<-a$ano;y<-a$valor
  id <- paste(territory,indicator,sep="-")
  stopifnot(length(y)==11,all(diff(t)==1),!anyNA(y),all(y>0))
  l <- lm(y~t);r<-resid(l);ac<-lag_cor(r)
  k <- coef(summary(l))[2,];ci<-confint(l)[2,]
  res(id,"Linear",id,"taxa por 100 mil por ano",k[1],ci[1],ci[2],k[4],nota="IC t nominal; diagnóstico de série curta e dependência em DIAGNOSTICOS.")
  check_diag(id,nrow(a),acf=ac,cook=max(cooks.distance(l)),note=paste("Cook máximo em",t[which.max(cooks.distance(l))]))
  res(id,"Theil–Sen",id,"taxa por 100 mil por ano",sen(t,y),nota="Mediana das inclinações de pares; sem IC de independência para série curta.")
  check_sens(id,"sem 2020–2021","Theil–Sen",sen(t[!t %in% 2020:2021],y[!t %in% 2020:2021]))
  check_sens(id,"sem 2020–2021","Linear",coef(lm(y~t,subset=!t %in% 2020:2021))[2])
  lsens <- sapply(seq_along(y),function(j)sen(t[-j],y[-j]))
  check_sens(id,"omissão de um ano; mínimo","Theil–Sen",min(lsens))
  check_sens(id,"omissão de um ano; máximo","Theil–Sen",max(lsens))
  m <- cor.test(t,y,method="kendall",exact=!anyDuplicated(y))
  res(id,"Mann–Kendall",id,"tau",unname(m$estimate),p=m$p.value,nota="Teste nominal sob independência; tau é descritivo nesta série anual curta.")
  mk[[length(mk)+1L]]<-data.frame(id,p_nominal=m$p.value,acf1_linear=ac)
  p <- prais(t,y)
  if (is.null(p)) not_run(id,"Prais–Winsten","Iteração não convergiu com rho estacionário")
  else {
    off<-qt(.975,9)*p$se
    res(id,"Prais–Winsten",id,"variação percentual anual",annual(p$beta),annual(p$beta-off),annual(p$beta+off),nota="IC condicional a rho estimado; n=11. Log natural e transformação 100*expm1(beta).")
    check_diag(paste0(id,"-PW"),nrow(a),acf=p$acf,rho=p$rho,note=paste("Iterações",p$it))
  }
  g <- segment(t,y)
  res(id,"Segmentada exploratória",id,"ano do nó selecionado pelo BIC",g$knot,nota="Grade de 0–1 nó; BIC penaliza localização. Sem p ou IC confirmatório.")
  res(id,"Segmentada exploratória",id,"melhor BIC com nó menos BIC sem nó",g$delta)
  if (!is.na(g$knot)) {
    res(id,"Segmentada exploratória",id,"inclinação antes do nó",g$b[2])
    res(id,"Segmentada exploratória",id,"inclinação depois do nó",g$b[2]+g$b[3])
  }
  for (j in seq_along(t)) check_sens(id,paste("sem",t[j]),"nó segmentado",segment(t[-j],y[-j])$knot)
  check_sens(id,"sem 2020–2021","nó segmentado",segment(t[!t %in% 2020:2021],y[!t %in% 2020:2021])$knot)
}
mk <- do.call(rbind,mk);mk$p_holm_exploratorio<-p.adjust(mk$p_nominal,method="holm")
save_table(mk,"MULTIPLICIDADE_KENDALL.csv")
results <- do.call(rbind,out)
save_table(results,"RESULTADOS_MODELOS.csv")
save_table(do.call(rbind,diag),"DIAGNOSTICOS_MODELOS.csv")
save_table(do.call(rbind,sens),"ANALISES_SENSIBILIDADE.csv")
if (length(skip)) save_table(do.call(rbind,skip),"MODELOS_NAO_EXECUTADOS.csv")
save_table(unique(results[c("id","metodo","alvo","status")]),"INVENTARIO_MODELOS.csv")
writeLines(capture.output(sessionInfo()),file.path(base,"ambiente_R.txt"))
cat(nrow(results),"estimativas",nrow(mk),"séries de tendência",nrow(region_flow),"fluxos região-ano\n")
